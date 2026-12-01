import { useEffect, useState } from "react";
import {
  ArrowLeftCircle,
  Download,
  FileSpreadsheet,
  KeyRound,
  LoaderCircle,
  LogOut,
  ShieldCheck,
  TriangleAlert,
} from "lucide-react";
import Header from "./Header.jsx";
import {
  adminCodigos,
  adminEstado,
  adminImportar,
  adminLogin,
  adminLogout,
  adminRenovarCodigos,
  cambiarPassword,
} from "../api.js";

function Alerta({ children }) {
  return (
    <div
      role="alert"
      className="mt-4 flex items-start gap-2 rounded-lg border border-red-300 bg-red-50 p-3 text-sm text-red-900"
    >
      <TriangleAlert size={18} className="mt-0.5 shrink-0" />
      <span>{children}</span>
    </div>
  );
}

export default function Admin({ onVolver }) {
  const [verificando, setVerificando] = useState(true);
  const [autenticado, setAutenticado] = useState(false);
  const [usuario, setUsuario] = useState("");
  const [usuarioForm, setUsuarioForm] = useState("");
  const [passwordForm, setPasswordForm] = useState("");
  const [archivo, setArchivo] = useState(null);
  const [resumen, setResumen] = useState(null);
  const [procesando, setProcesando] = useState(false);
  const [error, setError] = useState(null);
  const [passwordActual, setPasswordActual] = useState("");
  const [passwordNueva, setPasswordNueva] = useState("");

  useEffect(() => {
    adminEstado()
      .then((data) => {
        setAutenticado(data.autenticado);
        setUsuario(data.usuario ?? "");
      })
      .catch(() => setAutenticado(false))
      .finally(() => setVerificando(false));
  }, []);

  async function handleLogin(evento) {
    evento.preventDefault();
    setError(null);
    setProcesando(true);

    try {
      const data = await adminLogin(usuarioForm, passwordForm);
      setAutenticado(true);
      setUsuario(data.usuario);
      setPasswordForm("");
    } catch (err) {
      setError(err.message);
    } finally {
      setProcesando(false);
    }
  }

  async function handleImportar(evento) {
    evento.preventDefault();
    if (!archivo || procesando) return;

    setError(null);
    setResumen(null);
    setProcesando(true);

    try {
      setResumen(await adminImportar(archivo));
    } catch (err) {
      setError(err.message);
    } finally {
      setProcesando(false);
    }
  }

  async function handleVerCodigos() {
    if (procesando) return;

    setError(null);
    setResumen(null);
    setProcesando(true);

    try {
      const data = await adminCodigos();
      setResumen({
        ciclos: [],
        codigos: data.codigos,
        total_alumnos: data.alumnos,
      });
    } catch (err) {
      setError(err.message);
    } finally {
      setProcesando(false);
    }
  }

  async function handleRenovar() {
    if (procesando) return;

    const confirmado = window.confirm(
      "Se invalidarán todos los códigos actuales. ¿Desea renovarlos?"
    );
    if (!confirmado) return;

    setError(null);
    setResumen(null);
    setProcesando(true);

    try {
      const data = await adminRenovarCodigos();
      setResumen({
        ciclos: [],
        codigos: data.codigos,
        total_alumnos: data.alumnos,
      });
    } catch (err) {
      setError(err.message);
    } finally {
      setProcesando(false);
    }
  }

  async function handleLogout() {
    try {
      await adminLogout();
    } catch {
      setAutenticado(false);
      setUsuario("");
      setResumen(null);
      setArchivo(null);
    } finally {
      setAutenticado(false);
      setUsuario("");
      setResumen(null);
      setArchivo(null);
    }
  }

  async function handlePassword(evento) {
    evento.preventDefault();
    setError(null);
    setProcesando(true);

    try {
      await cambiarPassword(passwordActual, passwordNueva);
      setPasswordActual("");
      setPasswordNueva("");
    } catch (err) {
      setError(err.message);
    } finally {
      setProcesando(false);
    }
  }

  function descargarCsv() {
    if (!resumen?.codigos?.length) return;

    const filas = [
      ["dni", "nombre", "codigo"],
      ...resumen.codigos
        .filter((item) => item.codigo)
        .map((item) => [item.dni, item.nombre, item.codigo]),
    ];
    const contenido = filas
      .map((fila) =>
        fila.map((valor) => `"${String(valor).replace(/"/g, '""')}"`).join(",")
      )
      .join("\r\n");
    const url = URL.createObjectURL(
      new Blob([`\uFEFF${contenido}`], { type: "text/csv;charset=utf-8" })
    );
    const enlace = document.createElement("a");
    enlace.href = url;
    enlace.download = "codigos_entrega.csv";
    enlace.click();
    URL.revokeObjectURL(url);
  }

  if (verificando) {
    return (
      <div className="mx-auto my-10 max-w-[640px] rounded-2xl bg-white p-10 text-center shadow-lg">
        <LoaderCircle size={28} className="mx-auto animate-spin text-primary" />
        <p className="mt-3 text-gray-600">Verificando sesión...</p>
      </div>
    );
  }

  return (
    <div className="mx-auto my-10 max-w-[640px]">
      <div className="overflow-hidden rounded-2xl bg-white shadow-lg">
        <Header />

        <div className="p-6">
          <h2 className="mb-4 flex items-center gap-2 text-xl font-bold">
            <ShieldCheck size={22} className="text-primary" />
            Panel administrativo
          </h2>

          {!autenticado ? (
            <form onSubmit={handleLogin}>
              <label htmlFor="admin-usuario" className="mb-2 block font-bold">
                Usuario
              </label>
              <input
                id="admin-usuario"
                value={usuarioForm}
                onChange={(evento) => setUsuarioForm(evento.target.value)}
                autoComplete="username"
                className="w-full rounded-lg border border-gray-300 px-3 py-2 outline-none focus:border-primary"
              />

              <label htmlFor="admin-password" className="mb-2 mt-4 block font-bold">
                Contraseña
              </label>
              <input
                id="admin-password"
                type="password"
                value={passwordForm}
                onChange={(evento) => setPasswordForm(evento.target.value)}
                autoComplete="current-password"
                className="w-full rounded-lg border border-gray-300 px-3 py-2 outline-none focus:border-primary"
              />

              <button
                type="submit"
                disabled={procesando}
                className="mt-6 w-full rounded-lg bg-primary py-3 font-semibold text-white hover:bg-blue-900 disabled:opacity-70"
              >
                {procesando ? "Ingresando..." : "Ingresar"}
              </button>

              {error && <Alerta>{error}</Alerta>}
            </form>
          ) : (
            <>
              <p className="mb-5 text-sm text-gray-700">
                Sesión activa: <strong>{usuario}</strong>
              </p>

              <form onSubmit={handleImportar}>
                <label htmlFor="archivo-excel" className="mb-2 block font-bold">
                  Cargar notas desde Excel
                </label>
                <input
                  id="archivo-excel"
                  type="file"
                  accept=".xlsx,.xlsm"
                  onChange={(evento) => setArchivo(evento.target.files?.[0] ?? null)}
                  className="block w-full text-sm text-gray-700 file:mr-3 file:rounded-lg file:border-0 file:bg-primary file:px-4 file:py-2 file:text-white"
                />
                <p className="mt-2 text-xs text-gray-500">
                  El ciclo cargado se reemplaza. Los códigos existentes se conservan.
                </p>

                <button
                  type="submit"
                  disabled={!archivo || procesando}
                  className="mt-4 flex w-full items-center justify-center gap-2 rounded-lg bg-primary py-3 font-semibold text-white hover:bg-blue-900 disabled:cursor-not-allowed disabled:opacity-70"
                >
                  <FileSpreadsheet size={18} />
                  {procesando ? "Procesando..." : "Cargar y procesar"}
                </button>
              </form>

              <button
                type="button"
                onClick={handleVerCodigos}
                disabled={procesando}
                className="mt-3 w-full rounded-lg border border-primary px-4 py-2 text-sm font-semibold text-primary hover:bg-blue-50 disabled:opacity-70"
              >
                Ver y descargar códigos
              </button>

              <button
                type="button"
                onClick={handleRenovar}
                disabled={procesando}
                className="mt-3 w-full rounded-lg border border-amber-400 px-4 py-2 text-sm font-semibold text-amber-800 hover:bg-amber-50 disabled:opacity-70"
              >
                Renovar todos los códigos
              </button>

              {resumen && (
                <div className="mt-6 rounded-xl border border-blue-200 bg-blue-50 p-4">
                  <h3 className="font-bold">Resultado</h3>
                  <p className="mt-1 text-sm">
                    Total de alumnos procesados: {resumen.total_alumnos}
                  </p>

                  {resumen.ciclos.length > 0 && (
                    <table className="mt-3 w-full border-collapse text-sm">
                      <thead>
                        <tr className="bg-blue-100">
                          <th className="border border-gray-300 px-2 py-1">Ciclo</th>
                          <th className="border border-gray-300 px-2 py-1">Alumnos</th>
                          <th className="border border-gray-300 px-2 py-1">Nuevos</th>
                          <th className="border border-gray-300 px-2 py-1">Reutilizados</th>
                        </tr>
                      </thead>
                      <tbody>
                        {resumen.ciclos.map((ciclo) => (
                          <tr key={ciclo.ciclo} className="odd:bg-white">
                            <td className="border border-gray-300 px-2 py-1">{ciclo.ciclo}</td>
                            <td className="border border-gray-300 px-2 py-1 text-center">{ciclo.alumnos}</td>
                            <td className="border border-gray-300 px-2 py-1 text-center">{ciclo.codigos_nuevos}</td>
                            <td className="border border-gray-300 px-2 py-1 text-center">{ciclo.codigos_reutilizados}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  )}

                  {resumen.codigos.length > 0 && (
                    <>
                      <h4 className="mt-4 font-bold">Códigos generados</h4>
                      <p className="text-xs text-gray-600">
                        Se muestran una sola vez. Descárguelos antes de salir.
                      </p>
                      <div className="mt-2 max-h-64 overflow-auto">
                        <table className="w-full border-collapse text-sm">
                          <thead>
                            <tr className="bg-blue-100">
                              <th className="border border-gray-300 px-2 py-1">DNI</th>
                              <th className="border border-gray-300 px-2 py-1">Nombre</th>
                              <th className="border border-gray-300 px-2 py-1">Código</th>
                            </tr>
                          </thead>
                          <tbody>
                            {resumen.codigos.map((item) => (
                              <tr key={item.dni} className="odd:bg-white">
                                <td className="border border-gray-300 px-2 py-1">{item.dni}</td>
                                <td className="border border-gray-300 px-2 py-1">{item.nombre}</td>
                                <td className="border border-gray-300 px-2 py-1 text-center font-mono font-bold">
                                  {item.codigo || "No disponible"}
                                </td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>

                      <button
                        type="button"
                        onClick={descargarCsv}
                        className="mt-3 flex items-center gap-2 rounded-lg border border-primary px-4 py-2 text-sm font-semibold text-primary hover:bg-blue-50"
                      >
                        <Download size={16} />
                        Descargar códigos (CSV)
                      </button>
                    </>
                  )}
                </div>
              )}

              <form onSubmit={handlePassword} className="mt-6 border-t pt-5">
                <h3 className="mb-2 flex items-center gap-2 font-bold">
                  <KeyRound size={18} className="text-primary" />
                  Cambiar contraseña
                </h3>

                <input
                  type="password"
                  value={passwordActual}
                  onChange={(evento) => setPasswordActual(evento.target.value)}
                  placeholder="Contraseña actual"
                  autoComplete="current-password"
                  className="mb-2 w-full rounded-lg border border-gray-300 px-3 py-2 outline-none focus:border-primary"
                />
                <input
                  type="password"
                  value={passwordNueva}
                  onChange={(evento) => setPasswordNueva(evento.target.value)}
                  placeholder="Nueva contraseña"
                  autoComplete="new-password"
                  className="w-full rounded-lg border border-gray-300 px-3 py-2 outline-none focus:border-primary"
                />

                <button
                  type="submit"
                  disabled={procesando || !passwordActual || passwordNueva.length < 8}
                  className="mt-3 w-full rounded-lg border border-primary px-4 py-2 font-semibold text-primary hover:bg-blue-50 disabled:opacity-60"
                >
                  Actualizar contraseña
                </button>
              </form>

              {error && <Alerta>{error}</Alerta>}

              <div className="mt-6 grid grid-cols-2 gap-3">
                <button
                  type="button"
                  onClick={onVolver}
                  className="flex items-center justify-center gap-2 rounded-lg border border-gray-300 py-2 text-sm font-semibold text-gray-700 hover:bg-gray-50"
                >
                  <ArrowLeftCircle size={16} />
                  Consulta pública
                </button>
                <button
                  type="button"
                  onClick={handleLogout}
                  className="flex items-center justify-center gap-2 rounded-lg border border-red-300 py-2 text-sm font-semibold text-red-700 hover:bg-red-50"
                >
                  <LogOut size={16} />
                  Cerrar sesión
                </button>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
