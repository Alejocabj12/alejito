import type { Metadata, Viewport } from "next";
import { Geist } from "next/font/google";
import { APP_NOMBRE, APP_DESCRIPCION } from "@/lib/config";
import "./globals.css";

// Tipografía principal de la app (se descarga una sola vez y queda guardada).
const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

// Título y descripción que aparecen en la pestaña del navegador y en Google.
export const metadata: Metadata = {
  title: APP_NOMBRE,
  description: APP_DESCRIPCION,
};

// Ajustes para que la app se vea bien en el celular.
export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  themeColor: "#2563eb",
};

// El "layout" raíz envuelve TODAS las páginas de la app.
export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="es-AR" className={`${geistSans.variable} h-full antialiased`}>
      <body className="min-h-full flex flex-col">{children}</body>
    </html>
  );
}
