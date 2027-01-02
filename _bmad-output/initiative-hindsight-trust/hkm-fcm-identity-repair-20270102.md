# HKM FCM identity repair — 2027-01-02

- Root cause: the HKM Git common directory had no explicit FCM identity binding; the inferred name differed from the registered `knowledge-manager` identity. The corresponding WDA user credential was absent.
- Added the canonical HKM binding, preserving the existing QA binding. Verified the canonical checkout and its 9.49 worktree resolve to `knowledge-manager`.
- The existing deployed HKM curator credential matched the enabled FCM registry entry by SHA-256. A live authenticated `/v1/models` request with `x-fcm-project: knowledge-manager` returned HTTP 200. Restored that same credential to the WDA user environment. No secret values were recorded.
- Removed the 9.49 preflight unknown after verification. BMAD run `20270102-160417-f419` uses FCM/fcm and reached dev-running. Acceptance and review remain pending. No VPS configuration or banks were changed.
- Hermes: hindsight/t_0dcb9105.
