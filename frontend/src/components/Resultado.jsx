import {
  ArrowLeftCircle,
  BookOpenText,
  CircleUserRound,
  GraduationCap,
  IdCard,
  TriangleAlert,
  UserRoundX,
} from "lucide-react";

const ESTILOS = {
  validacion: "border-amber-300 bg-amber-50 text-amber-900",
  no_encontrado: "border-amber-300 bg-amber-50 text-amber-900",
  credenciales: "border-amber-300 bg-amber-50 text-amber-900",
  codigo: "border-amber-300 bg-amber-50 text-amber-900",
  intentos: "border-amber-300 bg-amber-50 text-amber-900",
  red: "border-red-300 bg-red-50 text-red-900",
  servidor: "border-red-300 bg-red-50 text-red-900",
};

function Alerta({ children, tipo = "servidor", id }) {
  const Icono = tipo === "no_encontrado" ? UserRoundX : TriangleAlert;

  return (
    <div
      id={id}
      role="alert"
      className={`flex items-start gap-2 rounded-lg border p-3 text-sm ${
        ESTILOS[tipo] ?? ESTILOS.servidor
      }`}
    >
      <Icono size={18} className="mt-0.5 shrink-0" />
      <span>{children}</span>
    </div>
  );
}

function BotonNuevaConsulta({ onClick }) {
  return (
    <button
      type="button"
      onClick={onClick}
      className="mt-3 flex w-full items-center justify-center gap-2 rounded-lg bg-primary py-3 font-semibold text-white transition hover:bg-blue-900"
    >
      <ArrowLeftCircle size={18} />
      Nueva consulta
    </button>
  );
}

function Campo({ icono: Icono, titulo, valor }) {
  return (
    <p className="flex items-center gap-2 text-sm text-gray-700">
      <Icono size={16} className="text-primary" />
      <strong>{titulo}:</strong>
      {valor}
    </p>
  );
}

export default function Resultado({ data, error, onNuevaConsulta }) {
  if (error) {
    const esValidacion = error.tipo === "validacion";

    return (
      <>
        <Alerta
          tipo={error.tipo}
          id={esValidacion ? `${error.campo ?? "dni"}-error` : undefined}
        >
          {error.mensaje}
        </Alerta>
        {!esValidacion && <BotonNuevaConsulta onClick={onNuevaConsulta} />}
      </>
    );
  }

  if (!data) return null;

  if (!data.ok) {
    return (
      <>
        <Alerta tipo="no_encontrado">
          {data.mensaje ?? (
            <>
              No se encontró ningún alumno con ese DNI. Comuníquese con los
              administradores para ser registrado.
            </>
          )}
        </Alerta>
        <BotonNuevaConsulta onClick={onNuevaConsulta} />
      </>
    );
  }

  return (
    <div className="rounded-xl border border-gray-200 bg-white p-4 shadow-sm">
      <h5 className="mb-3 flex items-center gap-2 text-lg font-semibold">
        <CircleUserRound size={20} className="text-primary" />
        {data.alumno}
      </h5>

      <hr className="mb-3" />

      <div className="space-y-2">
        <Campo icono={IdCard} titulo="DNI" valor={data.dni} />
        <Campo icono={GraduationCap} titulo="Ciclo" valor={data.ciclo} />
      </div>

      <hr className="my-3" />

      <h6 className="mb-3 flex items-center gap-2 font-semibold">
        <BookOpenText size={18} className="text-primary" />
        Cursos y notas
      </h6>

      <div className="overflow-x-auto">
        <table className="w-full border-collapse text-sm">
          <thead>
            <tr className="bg-blue-100">
              <th className="border border-gray-300 px-2 py-2">Curso</th>
              <th className="border border-gray-300 px-2 py-2 text-center">
                Nota
              </th>
              <th className="border border-gray-300 px-2 py-2 text-center">
                Estado
              </th>
            </tr>
          </thead>
          <tbody>
            {data.cursos.map((curso) => (
              <tr key={curso.curso} className="odd:bg-slate-50">
                <td className="border border-gray-300 px-2 py-2">
                  {curso.curso}
                </td>
                <td className="border border-gray-300 px-2 py-2 text-center">
                  {curso.nota}
                </td>
                <td className="border border-gray-300 px-2 py-2 text-center">
                  <span
                    className={`rounded px-2 py-1 text-xs font-semibold text-white ${
                      curso.estado ? "bg-green-600" : "bg-red-600"
                    }`}
                  >
                    {curso.estado ? "Aprobado" : "Desaprobado"}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="mt-3 rounded-lg border border-blue-200 bg-blue-50 p-3 text-sm">
        <strong>Promedio general:</strong> {data.promedio}
      </div>

      <BotonNuevaConsulta onClick={onNuevaConsulta} />
    </div>
  );
}
