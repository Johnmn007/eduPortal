import { useEffect, useState } from "react";
import App from "./App.jsx";
import Admin from "./components/Admin.jsx";

export default function Root() {
  const [ruta, setRuta] = useState(window.location.pathname);

  useEffect(() => {
    const actualizar = () => setRuta(window.location.pathname);
    window.addEventListener("popstate", actualizar);
    return () => window.removeEventListener("popstate", actualizar);
  }, []);

  useEffect(() => {
    const accesoOculto = (evento) => {
      if (
        ruta !== "/admin" &&
        evento.ctrlKey &&
        evento.altKey &&
        evento.key.toLowerCase() === "a"
      ) {
        evento.preventDefault();
        navegar("/admin");
      }
    };

    window.addEventListener("keydown", accesoOculto);
    return () => window.removeEventListener("keydown", accesoOculto);
  }, [ruta]);

  function navegar(destino) {
    if (window.location.pathname !== destino) {
      window.history.pushState({}, "", destino);
    }
    setRuta(destino);
    window.scrollTo(0, 0);
  }

  return ruta === "/admin" ? (
    <Admin onVolver={() => navegar("/")} />
  ) : (
    <App />
  );
}
