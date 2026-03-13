import Link from "next/link";

export default function NotFound() {
  return (
    <div className="text-center py-24">
      <p className="text-5xl font-bold text-gray-200">404</p>
      <p className="text-gray-500 mt-4">That page doesn&apos;t exist.</p>
      <Link href="/" className="mt-6 inline-block text-sm text-blue-500 hover:underline">
        ← Back to overview
      </Link>
    </div>
  );
}
