import Link from "next/link";
import NavbarAuthSection from "@/components/NavbarAuthSection";

export function Navbar() {
  return (
    <header className="border-b border-gray-200 bg-white sticky top-0 z-30">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 h-14 flex items-center justify-between">
        <Link href="/" className="font-bold text-gray-900 tracking-tight">
          RWA Crypto
          <span className="ml-2 text-xs font-normal text-gray-400 uppercase tracking-widest">XRPL</span>
        </Link>
        <nav className="flex items-center gap-6 text-sm text-gray-600">
          <Link href="/"       className="hover:text-gray-900 transition-colors">Overview</Link>
          <Link href="/assets" className="hover:text-gray-900 transition-colors">Assets</Link>
          <Link href="/issuers" className="hover:text-gray-900 transition-colors">Issuers</Link>
          <Link href="/rankings" className="hover:text-gray-900 transition-colors">Rankings</Link>
          <a
            href="http://localhost:8000/docs"
            target="_blank"
            rel="noreferrer"
            className="text-gray-400 hover:text-gray-700 transition-colors"
          >
            API Docs ↗
          </a>
          <NavbarAuthSection />
        </nav>
      </div>
    </header>
  );
}
