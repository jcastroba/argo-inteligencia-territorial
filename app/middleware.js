// Vercel Routing Middleware: login para toda la app (páginas y datos JSON).
// Usuarios en la variable de entorno ARGO_USERS = {"usuario":"contraseña",...};
// ARGO_SECRET firma la cookie de sesión. Sin estas variables nadie entra.
export const config = { matcher: '/((?!favicon\\.ico).*)' }

const enc = new TextEncoder()
const DIAS = 30

async function firma(texto) {
  const key = await crypto.subtle.importKey('raw', enc.encode(process.env.ARGO_SECRET || ''),
    { name: 'HMAC', hash: 'SHA-256' }, false, ['sign'])
  const sig = new Uint8Array(await crypto.subtle.sign('HMAC', key, enc.encode(texto)))
  return btoa(String.fromCharCode(...sig)).replace(/[+/=]/g, c => ({ '+': '-', '/': '_', '=': '' })[c])
}

async function sesionValida(req) {
  if (!process.env.ARGO_SECRET) return false
  const m = (req.headers.get('cookie') || '').match(/(?:^|;\s*)argo=([^;]+)/)
  if (!m) return false
  const [user, exp, sig] = decodeURIComponent(m[1]).split('.')
  return +exp > Date.now() && sig === await firma(`${user}.${exp}`) && user in usuarios()
}

function usuarios() {
  try {
    const u = JSON.parse(process.env.ARGO_USERS || '{}')
    return Object.fromEntries(Object.entries(u).map(([k, v]) => [k.trim().toLowerCase(), v]))
  } catch { return {} }
}

const esc = s => String(s).replace(/[&<>"]/g, c => `&#${c.charCodeAt(0)};`)
const pagina = (error = '', user = '') => new Response(`<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Argo · Ingresar</title><style>
body{margin:0;min-height:100vh;display:grid;place-items:center;background:#F9F3EA;color:#1B2A47;font:400 15px/1.5 Montserrat,system-ui,sans-serif}
form{background:#fff;border:1px solid #E2D6C4;border-radius:12px;padding:32px;width:min(320px,90vw);display:grid;gap:12px}
h1{margin:0;font-size:22px;letter-spacing:.08em}small{display:block;font-size:11px;letter-spacing:.18em;color:#CE1F44}
label{display:grid;gap:4px;font-size:13px;font-weight:600}
input{font:inherit;padding:8px 10px;border:1px solid #E2D6C4;border-radius:8px}
button{font:inherit;font-weight:700;padding:10px;border:0;border-radius:8px;background:#CE1F44;color:#fff;cursor:pointer}
.err{color:#B0102F;font-size:13px;margin:0}
</style></head><body><form method="post" action="/login">
<h1>ARGO<small>INTELIGENCIA 2027</small></h1>
<label>Usuario<input name="user" autocomplete="username" required autofocus value="${esc(user)}"></label>
<label>Contraseña<input name="pass" type="password" autocomplete="current-password" required></label>
${error ? `<p class="err" role="alert">${esc(error)}</p>` : ''}<button>Ingresar</button>
</form></body></html>`, { status: 401, headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store' } })

export default async function middleware(req) {
  const url = new URL(req.url)

  if (url.pathname === '/logout') return new Response(null, { status: 303,
    headers: { location: '/', 'set-cookie': 'argo=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax' } })

  if (url.pathname === '/login' && req.method === 'POST') {
    const f = await req.formData()
    const user = String(f.get('user') || '').trim().toLowerCase()
    const pass = String(f.get('pass') || '')
    const u = usuarios()
    if (!process.env.ARGO_SECRET || !(user in u) || u[user] !== pass) return pagina('Usuario o contraseña incorrectos.', f.get('user'))
    const exp = Date.now() + DIAS * 864e5
    const val = encodeURIComponent(`${user}.${exp}.${await firma(`${user}.${exp}`)}`)
    return new Response(null, { status: 303, headers: { location: '/',
      'set-cookie': `argo=${val}; Path=/; Max-Age=${DIAS * 86400}; HttpOnly; Secure; SameSite=Lax` } })
  }

  if (await sesionValida(req)) return // sigue a la app
  return pagina()
}
