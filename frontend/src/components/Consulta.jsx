import { KeyRound, LoaderCircle, Search, UserRound } from "lucide-react";

function Campo({ id, etiqueta, valor, onChange, invalido, placeholder, icono: Icono }) {
  return (
    <div className="min-w-0">
      <label htmlFor={id} className="mb-2 block text-sm font-bold">
        {etiqueta}
      </label>

      <div className="flex">
        <span className="flex items-center rounded-l-lg border border-r-0 border-gray-300 bg-gray-50 px-3 text-gray-600">
          <Icono size={18} />
        </span>
        <input
          id={id}
          value={valor}
          onChange={(evento) => onChange(evento.target.value)}
          inputMode="numeric"
          autoComplete="off"
          placeholder={placeholder}
          aria-invalid={invalido || undefined}
          aria-describedby={invalido ? `${id}-error` : undefined}
          className={`w-full rounded-r-lg border px-3 py-2 text-lg outline-none focus:ring-1 ${
            invalido
              ? "border-red-400 focus:border-red-500 focus:ring-red-500"
              : "border-gray-300 focus:border-primary focus:ring-primary"
          }`}
        />
      </div>
    </div>
  );
}

export default function Consulta({
  dni,
  codigo,
  onDniChange,
  onCodigoChange,
  onConsultar,
  cargando,
  invalidoDni,
  invalidoCodigo,
  children,
}) {
  return (
    <form
      className="p-6"
      onSubmit={(evento) => {
        evento.preventDefault();
        onConsultar();
      }}
    >
      <div className="mt-4 grid grid-cols-2 gap-3">
        <Campo
          id="dni"
          etiqueta="DNI del estudiante"
          valor={dni}
          onChange={onDniChange}
          invalido={invalidoDni}
          placeholder="Ingrese DNI"
          icono={UserRound}
        />

        <Campo
          id="codigo"
          etiqueta="Código de verificación"
          valor={codigo}
          onChange={onCodigoChange}
          invalido={invalidoCodigo}
          placeholder="Ingrese su código"
          icono={KeyRound}
        />
      </div>

      <button
        type="submit"
        disabled={cargando}
        className={`mt-6 flex w-full items-center justify-center gap-2 rounded-lg bg-primary py-3 text-lg font-semibold text-white transition ${
          cargando ? "cursor-not-allowed opacity-70" : "hover:bg-blue-900"
        }`}
      >
        {cargando ? (
          <LoaderCircle size={20} className="animate-spin" />
        ) : (
          <Search size={20} />
        )}
        {cargando ? "Consultando..." : "Consultar"}
      </button>

      <div className="mt-5">{children}</div>
    </form>
  );
}
