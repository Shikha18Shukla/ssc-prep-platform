/**
 * Pure guards for authentication-session races.
 *
 * A slow `/auth/me` response for an old token must never clear or overwrite a
 * newer session created by a fresh login, signup, or Google exchange.
 */

export function shouldHandleSessionExpiry(
  failedToken: string | null | undefined,
  currentToken: string | null,
): boolean {
  // Events without a token are legacy/manual and keep the old behaviour.
  return !failedToken || failedToken === currentToken;
}

export function shouldApplyRestoredSession(
  requestToken: string,
  currentToken: string | null,
): boolean {
  return requestToken === currentToken;
}

export function expiredTokenFromEvent(event: Event): string | null {
  const detail = (event as CustomEvent<{ token?: unknown }>).detail;
  return typeof detail?.token === "string" ? detail.token : null;
}

export type ProtectedRouteState = "loading" | "redirect" | "allow";

export function protectedRouteState(
  isLoading: boolean,
  isAuthenticated: boolean,
): ProtectedRouteState {
  if (isLoading) return "loading";
  return isAuthenticated ? "allow" : "redirect";
}
