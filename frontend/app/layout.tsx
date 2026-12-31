import "./style.css";
import type { ReactNode } from "react";
export const metadata = {
  title: "AIFlow Architect",
  description:
    "Espacio de consulta con modelos locales y fuentes verificables.",
};
export default function Layout({ children }: { children: ReactNode }) {
  return (
    <html lang="es">
      <body>{children}</body>
    </html>
  );
}
