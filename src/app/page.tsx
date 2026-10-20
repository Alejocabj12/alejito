import { APP_NOMBRE, APP_DESCRIPCION } from "@/lib/config";

// Portada de la app: lo primero que ve alguien que entra a la dirección principal.
// Por ahora es simple; en la Etapa 3 los botones van a llevar al login y al registro.
export default function Portada() {
  return (
    <main className="flex flex-1 flex-col items-center justify-center px-4 py-12">
      <div className="w-full max-w-md text-center">
        <p className="text-sm font-semibold uppercase tracking-wide text-blue-600">
          Para servicios técnicos
        </p>
        <h1 className="mt-2 text-4xl font-bold">{APP_NOMBRE}</h1>
        <p className="mt-4 text-lg text-slate-600">{APP_DESCRIPCION}</p>

        <div className="mt-8 flex flex-col gap-3">
          <a
            href="/registro"
            className="rounded-xl bg-blue-600 px-4 py-3 font-semibold text-white hover:bg-blue-700"
          >
            Crear cuenta para mi taller
          </a>
          <a
            href="/login"
            className="rounded-xl border border-slate-300 bg-white px-4 py-3 font-semibold hover:bg-slate-100"
          >
            Ya tengo cuenta
          </a>
        </div>

        <p className="mt-10 text-sm text-slate-500">
          ✅ Etapa 1 funcionando: el proyecto está andando en tu compu.
        </p>
      </div>
    </main>
  );
}
