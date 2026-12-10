import assert from "node:assert/strict";
import test from "node:test";

import {
  expiredTokenFromEvent,
  protectedRouteState,
  shouldApplyRestoredSession,
  shouldHandleSessionExpiry,
} from "../src/services/session.ts";

test("a stale 401 never clears a newer login session", () => {
  const oldToken = "old-session-token";
  const newToken = "new-session-token";

  assert.equal(shouldHandleSessionExpiry(oldToken, newToken), false);
  assert.equal(shouldHandleSessionExpiry(newToken, newToken), true);
  assert.equal(shouldHandleSessionExpiry(oldToken, null), false);
  assert.equal(shouldHandleSessionExpiry(undefined, newToken), true);
});

test("a restored /auth/me result only applies while its token is current", () => {
  assert.equal(shouldApplyRestoredSession("old-token", "new-token"), false);
  assert.equal(shouldApplyRestoredSession("same-token", "same-token"), true);
  assert.equal(shouldApplyRestoredSession("old-token", null), false);
});

test("late restore results cannot overwrite a login that happened meanwhile", () => {
  let storedToken = "expired-token";
  const restoreToken = storedToken;

  // The user signs in while the restore request is still in flight.
  storedToken = "fresh-token";

  assert.equal(shouldApplyRestoredSession(restoreToken, storedToken), false);
  assert.equal(shouldHandleSessionExpiry(restoreToken, storedToken), false);
  assert.equal(storedToken, "fresh-token");
});

test("expired-session events expose only the failed token", () => {
  const event = { detail: { token: "failed-token" } } as unknown as Event;
  assert.equal(expiredTokenFromEvent(event), "failed-token");

  const legacy = {} as Event;
  assert.equal(expiredTokenFromEvent(legacy), null);
});

test("protected routes wait for auth loading and never bounce a valid session", () => {
  assert.equal(protectedRouteState(true, false), "loading");
  assert.equal(protectedRouteState(true, true), "loading");
  assert.equal(protectedRouteState(false, true), "allow");
  assert.equal(protectedRouteState(false, false), "redirect");
});
