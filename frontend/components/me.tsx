"use client";
import { createContext, useContext } from "react";
import type { Me } from "@/lib/types";

export const MeCtx = createContext<Me | null>(null);
export const useMe = () => useContext(MeCtx)!;
export const HOME: Record<Me["role"], string> = { GESTIONNAIRE: "/espace/tableau", LIVREUR: "/espace/tournee", CLIENT: "/espace/mes-colis" };
