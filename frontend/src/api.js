async function solicitar(url, opciones = {}) {
  let respuesta;

  try {
    respuesta = await fetch(url, { credentials: "same-origin", ...opciones });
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

export function adminLogin(usuario, password) {
  return solicitar(
    "/api/admin/login",
    json({ method: "POST", body: JSON.stringify({ usuario, password }) })
  );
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

export function adminLogout() {
  return solicitar("/api/admin/logout", { method: "POST" });
}
