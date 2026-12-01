const API_BASE = (import.meta.env?.VITE_API_URL || "").replace(/\/+$/, "");
const TOKEN_KEY = "admin_session_token";

function leerToken() {
  if (!API_BASE) return "";
  try {
    return window.sessionStorage.getItem(TOKEN_KEY) || "";
  } catch {
    return "";
  }
}

function guardarToken(token) {
  if (!API_BASE) return;
  try {
    if (token) window.sessionStorage.setItem(TOKEN_KEY, token);
    else window.sessionStorage.removeItem(TOKEN_KEY);
  } catch {
    // Ignore storage errors in restricted contexts
  }
}

async function solicitar(url, opciones = {}) {
  const token = leerToken();
  const headers = { ...opciones.headers };

  if (token && url.startsWith("/api/admin/") && !headers.Authorization) {
    headers.Authorization = `Bearer ${token}`;
  }

  let respuesta;

  try {
    respuesta = await fetch(`${API_BASE}${url}`, {
      credentials: API_BASE ? "include" : "same-origin",
      ...opciones,
      headers,
    });
  } catch {
    throw Object.assign(
      new Error(
        "No se pudo conectar con el servidor. Revise su conexión e intente nuevamente."
      ),
      { tipo: "red" }
    );
  }

  const data = await respuesta.json().catch(() => null);

  if (!respuesta.ok) {
    if (respuesta.status === 401 && url.startsWith("/api/admin/")) {
      guardarToken("");
    }
    throw Object.assign(
      new Error(
        data?.mensaje ?? "No se pudo completar la solicitud. Intente nuevamente."
      ),
      { tipo: data?.tipo ?? "servidor" }
    );
  }

  if (!data || typeof data.ok !== "boolean") {
    throw Object.assign(new Error("El servidor devolvió una respuesta inesperada."), {
      tipo: "servidor",
    });
  }

  return data;
}

function json(opciones) {
  return {
    ...opciones,
    headers: { "Content-Type": "application/json", ...opciones.headers },
  };
}

export function consultarAlumno(dni, codigo) {
  return solicitar(
    "/api/consultar",
    json({ method: "POST", body: JSON.stringify({ dni, codigo }) })
  );
}

export async function adminLogin(usuario, password) {
  const data = await solicitar(
    "/api/admin/login",
    json({ method: "POST", body: JSON.stringify({ usuario, password }) })
  );
  if (data.token) {
    guardarToken(data.token);
  }
  return data;
}

export function adminEstado() {
  return solicitar("/api/admin/estado");
}

export function adminImportar(archivo) {
  const datos = new FormData();
  datos.append("archivo", archivo);
  return solicitar("/api/admin/importar", { method: "POST", body: datos });
}

export function adminCodigos() {
  return solicitar("/api/admin/codigos");
}

export function adminRenovarCodigos() {
  return solicitar("/api/admin/renovar-codigos", { method: "POST" });
}

export function cambiarPassword(actual, nueva) {
  return solicitar(
    "/api/admin/password",
    json({ method: "POST", body: JSON.stringify({ actual, nueva }) })
  );
}

export async function adminLogout() {
  try {
    return await solicitar("/api/admin/logout", { method: "POST" });
  } finally {
    guardarToken("");
  }
}
