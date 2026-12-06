import type { Metadata } from "next";
import { JetBrains_Mono, Space_Grotesk } from "next/font/google";
import "./globals.css";

const mono = JetBrains_Mono({ subsets: ["latin"], variable: "--mono" });
const display = Space_Grotesk({ subsets: ["latin"], weight: ["500", "700"], variable: "--display" });

export const metadata: Metadata = {
  title: "03s9 · Vitor Góngora",
  description: "Dados, backend, IA e DevOps.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="pt-BR" className={`${mono.variable} ${display.variable}`}>
      <body>{children}</body>
    </html>
  );
}
