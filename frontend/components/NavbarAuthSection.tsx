"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { getMe, logout } from "@/lib/api";

interface UserInfo {
  email: string;
}

export default function NavbarAuthSection() {
  const [user, setUser] = useState<UserInfo | null>(null);
  const router = useRouter();

  useEffect(() => {
    getMe()
      .then((u) => setUser({ email: u.email }))
      .catch(() => setUser(null));
  }, []);

  const handleSignOut = async () => {
    await logout();
    router.push("/auth/login");
  };

  if (!user) return null;

  return (
    <div className="flex items-center gap-4">
      <span className="text-sm text-gray-600">{user.email}</span>
      <button
        onClick={handleSignOut}
        className="text-sm text-gray-500 hover:text-gray-900 transition-colors"
      >
        Sign out
      </button>
    </div>
  );
}
