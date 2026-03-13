"use client";

import React from "react";

interface AuthFormProps {
  title: string;
  children: React.ReactNode;
}

export default function AuthForm({ title, children }: AuthFormProps) {
  return (
    <div className="min-h-screen bg-gray-50 flex items-start justify-center pt-16 px-4">
      <div className="bg-white border border-gray-200 rounded-xl p-8 max-w-md w-full">
        <h1 className="text-2xl font-semibold text-gray-900 mb-6">{title}</h1>
        {children}
      </div>
    </div>
  );
}
