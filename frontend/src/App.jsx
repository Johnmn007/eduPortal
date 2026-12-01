import { useState } from "react";
import Consulta from "./components/Consulta.jsx";
import Header from "./components/Header.jsx";
import Loader from "./components/Loader.jsx";
import Resultado from "./components/Resultado.jsx";
import { consultarAlumno } from "./api.js";
import {
  limitarCodigo,
  limitarDni,
  LONGITUD_CODIGO,
  validarCodigo,
  validarDni,
} from "./validacion.js";

export default function App() {
  const [dni, setDni] = useState("");
  const [codigo, setCodigo] = useState("");
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  const [cargando, setCargando] = useState(false);

  async function handleConsultar() {
    if (cargando) return;

    const dniValidado = validarDni(dni);
    const codigoValidado = validarCodigo(codigo);
    setData(null);

    if (!dniValidado.valido) {
      setError({ tipo: "validacion", campo: "dni", mensaje: dniValidado.mensaje });
      return;
    }

    if (!codigoValidado.valido) {
      setError({
        tipo: "validacion",
        campo: "codigo",
        mensaje: codigoValidado.mensaje,
      });
      return;
    }

    setError(null);
    setCargando(true);

    try {
      setData(await consultarAlumno(dniValidado.dni, codigoValidado.codigo));
    } catch (err) {
      setData(null);
      setError({ tipo: err.tipo ?? "servidor", mensaje: err.message });
    } finally {
      setCargando(false);
    }
  }

  function handleCampoChange(campo, valor) {
    setData(null);

    const { valor: permitido, excedido, invalido } =
      campo === "dni" ? limitarDni(valor) : limitarCodigo(valor);
    const etiqueta = campo === "dni" ? "DNI" : "código";

    if (campo === "dni") setDni(permitido);
    else setCodigo(permitido);

    if (invalido) {
      setError({
        tipo: "validacion",
        campo,
        mensaje: `El ${etiqueta} solo debe contener números.`,
      });
    } else if (excedido) {
      setError({
        tipo: "validacion",
        campo,
        mensaje:
          campo === "dni"
            ? "Solo se permiten 8 dígitos."
            : `Solo se permiten ${LONGITUD_CODIGO} dígitos.`,
      });
    } else {
      setError(null);
    }
  }

  function nuevaConsulta() {
    setDni("");
    setCodigo("");
    setData(null);
    setError(null);
    document.getElementById("dni")?.focus();
  }

  return (
    <div className="mx-auto my-10 max-w-[480px]">
      <div className="overflow-hidden rounded-2xl bg-white shadow-lg">
        <Header />

        <Consulta
          dni={dni}
          codigo={codigo}
          onDniChange={(valor) => handleCampoChange("dni", valor)}
          onCodigoChange={(valor) => handleCampoChange("codigo", valor)}
          onConsultar={handleConsultar}
          cargando={cargando}
          invalidoDni={error?.tipo === "validacion" && error.campo === "dni"}
          invalidoCodigo={error?.tipo === "validacion" && error.campo === "codigo"}
        >
          <Resultado
            data={data}
            error={error}
            onNuevaConsulta={nuevaConsulta}
          />
        </Consulta>

        <div className="px-5 py-5 text-center text-[13px] text-gray-600">
          Sistema Académico IESTP Suiza
          <br />
          Versión 2.0
          <br />
        </div>
      </div>

      <Loader visible={cargando} />
    </div>
  );
}
