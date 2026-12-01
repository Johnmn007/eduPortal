export default function Header() {
  return (
    <div className="bg-primary px-8 py-7 text-center text-white">
      <img
        src="/logo.svg"
        alt="Logo IESTP Suiza"
        className="mx-auto mb-4 h-28 w-28 rounded-full bg-white p-2 object-contain"
      />

      <h1 className="text-3xl font-bold">IESTP SUIZA</h1>
      <h4 className="mt-1 text-base">Desarrollo de Siatemas de Informacion</h4>
      <p className="mt-2 text-sm text-blue-100">Consulta de Promedios</p>
    </div>
  );
}
