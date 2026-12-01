export default function Loader({ visible }) {
  return (
    <div
      className={`fixed inset-0 z-[9999] flex items-center justify-center bg-white/75 ${
        visible ? "" : "hidden"
      }`}
    >
      <div className="text-center">
        <div
          role="status"
          className="mx-auto h-10 w-10 animate-spin rounded-full border-4 border-blue-200 border-t-primary"
        />
        <p className="mt-3 font-bold">Consultando información...</p>
      </div>
    </div>
  );
}
