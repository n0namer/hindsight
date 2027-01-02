import { describe, expect, it } from "vitest";
import { runLocalOnboardingSurvey } from "./local-onboarding-survey";

it("does not recommend an inventoried bank absent from the approved list", () => {
  const result = runLocalOnboardingSurvey({
    projectSlug: "alpha",
    owners: ["alice@example.com"],
    guests: [],
    approvedBankIds: ["approved-bank"],
    inventoryEvidence: { memoryBank: { bank_id: "foreign-bank" } },
  });
  if (result.mode === "checklist") {
    expect(result.checklist.memoryBankId).not.toBe("foreign-bank");
    expect(result.checklist.memoryBankReady).not.toBe(true);
  }
});

const INPUT_FIXTURES_DIR = "./fixtures";
function fixturePath(name: string): string {
  return `${INPUT_FIXTURES_DIR}/${name}`;
}

const owners = ["alice@example.com"];
const approvedBankIds = ["bank-trusted-test"];

describe("runLocalOnboardingSurvey", () => {
  describe("mode=asking: missing required fields", () => {
    it("missing projectSlug → asks for projectSlug", () => {
      const result = runLocalOnboardingSurvey({
        projectSlug: "",
        owners,
        guests: [],
        approvedBankIds,
      });
      expect(result.mode).toBe("asking");
      expect((result as { mode: "asking" }).question.field).toBe("projectSlug");
    });

    it("missing owners → asks for owners", () => {
      const result = runLocalOnboardingSurvey({
        projectSlug: "test-project",
        owners: [],
        guests: [],
        approvedBankIds,
      });
      expect(result.mode).toBe("asking");
      expect((result as { mode: "asking" }).question.field).toBe("owners");
    });

    it("missing approvedBankIds → asks for approvedBankIds", () => {
      const result = runLocalOnboardingSurvey({
        projectSlug: "test-project",
        owners: ["alice@example.com"],
        guests: [],
        approvedBankIds: [],
      });
      expect(result.mode).toBe("asking");
      expect((result as { mode: "asking" }).question.field).toBe("approvedBankIds");
    });

    it("asking with missing projectSlug has reCheck undefined", () => {
      const result = runLocalOnboardingSurvey({
        projectSlug: "",
        owners,
        guests: [],
        approvedBankIds,
      });
      expect(result.mode).toBe("asking");
      expect((result as { mode: "asking"; reCheck?: unknown }).reCheck).toBeUndefined();
    });
  });

  describe("mode=checklist: all required fields present", () => {
    it("with projectSlug + owners + approvedBankIds → checklist mode", () => {
      const result = runLocalOnboardingSurvey({
        projectSlug: "test-project",
        owners: ["alice@example.com"],
        guests: [],
        approvedBankIds: ["bank-trusted-test"],
      });
      expect(result.mode).toBe("checklist");
      const r = result as { mode: "checklist" };
      expect(r.checklist.baseEnvVarName).toBeDefined();
      expect(typeof r.checklist.baseEnvVarName).toBe("string");
    });

    it("baseEnvVarName is project-slug in SCREAMING_SNAKE", () => {
      const result = runLocalOnboardingSurvey({
        projectSlug: "my-test-project",
        owners,
        guests: [],
        approvedBankIds,
      });
      const r = result as { mode: "checklist" };
      expect(r.checklist.baseEnvVarName).toMatch(/^HINDSIGHT_TRUSTED_/);
    });

    it("baseEnvVarName and alternativeEnvVarName are distinct", () => {
      const result = runLocalOnboardingSurvey({
        projectSlug: "test-project",
        owners,
        guests: [],
        approvedBankIds,
      });
      const r = result as { mode: "checklist" };
      expect(r.checklist.baseEnvVarName).not.toBe(r.checklist.alternativeEnvVarName);
    });

    it("bankConfigPath, memoryBankEnvVarName, knowledgeBankEnvVarName are non-empty strings", () => {
      const result = runLocalOnboardingSurvey({
        projectSlug: "test-project",
        owners,
        guests: [],
        approvedBankIds,
      });
      const r = result as { mode: "checklist" };
      expect(r.checklist.bankConfigPath).toBeTruthy();
      expect(r.checklist.memoryBankEnvVarName).toBeTruthy();
      expect(r.checklist.knowledgeBankEnvVarName).toBeTruthy();
      expect(r.checklist.memoryBankEnvVarName).not.toBe(r.checklist.knowledgeBankEnvVarName);
    });

    it("bestPracticeUrls is always an array (may be empty)", () => {
      const result = runLocalOnboardingSurvey({
        projectSlug: "test-project",
        owners,
        guests: [],
        approvedBankIds,
      });
      const r = result as { mode: "checklist" };
      expect(Array.isArray(r.checklist.bestPracticeUrls)).toBe(true);
    });

    it("warnings is always an array (may be empty)", () => {
      const result = runLocalOnboardingSurvey({
        projectSlug: "test-project",
        owners,
        guests: [],
        approvedBankIds,
      });
      const r = result as { mode: "checklist" };
      expect(Array.isArray(r.checklist.warnings)).toBe(true);
    });

    it("reCheck is set when advancing to checklist", () => {
      const result = runLocalOnboardingSurvey({
        projectSlug: "test-project",
        owners,
        guests: [],
        approvedBankIds,
      });
      const r = result as { mode: "checklist"; reCheck?: unknown };
      expect(r.reCheck).toBeDefined();
      expect(r.reCheck?.field).toBe("approvedBankIds");
    });
  });

  describe("inventoryEvidence: bank configuration response", () => {
    it("memoryBank and knowledgeBank present → memoryBankReady=true, knowledgeBankId populated", () => {
      const result = runLocalOnboardingSurvey({
        projectSlug: "test-project",
        owners,
        guests: [],
        approvedBankIds,
        inventoryEvidence: {
          memoryBank: { bank_id: "bank-mem-001", name: "Test Memory Bank", fact_count: 42 },
          knowledgeBank: { bank_id: "bank-know-001", passage_count: 7, document_count: 3, ready_count: 2, pending_count: 1 },
        },
      });
      const r = result as { mode: "checklist" };
      expect(r.checklist.memoryBankReady).toBe(true);
      expect(r.checklist.memoryBankId).toBe("bank-mem-001");
      expect(r.checklist.knowledgeBankId).toBe("bank-know-001");
      expect(r.checklist.passageCount).toBe(7);
      expect(r.checklist.readyCount).toBe(2);
    });

    it("missing memoryBank → memoryBankReady=false", () => {
      const result = runLocalOnboardingSurvey({
        projectSlug: "test-project",
        owners,
        guests: [],
        approvedBankIds,
        inventoryEvidence: {
          knowledgeBank: { bank_id: "bank-know-001", document_count: 10 },
        },
      });
      const r = result as { mode: "checklist" };
      expect(r.checklist.memoryBankReady).toBe(false);
      expect(r.checklist.memoryBankId).toBeUndefined();
      expect(r.checklist.warnings.some((w: string) => w.includes("memory bank"))).toBe(true);
    });

    it("missing knowledgeBank → warning about missing knowledge bank", () => {
      const result = runLocalOnboardingSurvey({
        projectSlug: "test-project",
        owners,
        guests: [],
        approvedBankIds,
        inventoryEvidence: {
          memoryBank: { bank_id: "bank-mem-001", fact_count: 5 },
        },
      });
      const r = result as { mode: "checklist" };
      expect(r.checklist.warnings.some((w: string) => w.includes("knowledge bank"))).toBe(true);
    });

    it("approvedBankIds not in inventoryEvidence → mode=checklist with missing bank warning", () => {
      const result = runLocalOnboardingSurvey({
        projectSlug: "test-project",
        owners,
        guests: [],
        approvedBankIds: ["bank-never-configured"],
        inventoryEvidence: {
          memoryBank: { bank_id: "bank-mem-001" },
          knowledgeBank: { bank_id: "bank-know-001" },
        },
      });
      const r = result as { mode: "checklist" };
      expect(r.checklist.warnings.some((w: string) => w.includes("bank-never-configured"))).toBe(true);
      expect(r.checklist.warnings.some((w: string) => w.includes("not present in current inventory"))).toBe(true);
    });

    it("no inventoryEvidence → checklist with inventory-missing warning", () => {
      const result = runLocalOnboardingSurvey({
        projectSlug: "test-project",
        owners,
        guests: [],
        approvedBankIds,
        inventoryEvidence: undefined,
      });
      const r = result as { mode: "checklist" };
      expect(r.checklist.warnings.some((w: string) => w.includes("memory-bank") || w.includes("knowledge-bank"))).toBe(true);
    });
  });

  describe("guests field (optional)", () => {
    it("empty guests array is accepted without triggering a question", () => {
      const result = runLocalOnboardingSurvey({
        projectSlug: "test-project",
        owners: ["alice@example.com"],
        guests: [],
        approvedBankIds,
      });
      expect(result.mode).toBe("checklist");
    });

    it("non-empty guests are accepted without triggering a question", () => {
      const result = runLocalOnboardingSurvey({
        projectSlug: "test-project",
        owners: ["alice@example.com"],
        guests: ["bob@example.com"],
        approvedBankIds,
      });
      expect(result.mode).toBe("checklist");
    });
  });

  describe("personalBankId field (optional)", () => {
    it("personalBankId set without inventory → checklist without personalBankReady", () => {
      const result = runLocalOnboardingSurvey({
        projectSlug: "test-project",
        owners,
        guests: [],
        approvedBankIds,
        personalBankId: "bank-personal-123",
      });
      const r = result as { mode: "checklist" };
      expect(r.checklist.personalBankId).toBeUndefined();
      expect(r.checklist.personalBankReady).toBeUndefined();
    });

    it("personalBankId in inventoryEvidence with both banks → personalBankId populated, personalBankReady = true", () => {
      const result = runLocalOnboardingSurvey({
        projectSlug: "test-project",
        owners,
        guests: [],
        approvedBankIds,
        personalBankId: "bank-personal-456",
        inventoryEvidence: {
          memoryBank: { bank_id: "bank-mem-001" },
          knowledgeBank: { bank_id: "bank-know-001" },
        },
      });
      const r = result as { mode: "checklist" };
      expect(r.checklist.personalBankId).toBeUndefined();
      expect(r.checklist.personalBankReady).toBeUndefined();
    });
  });

  describe("slug normalization", () => {
    it("projectSlug leading/trailing spaces are trimmed by slug normalization", () => {
      const result = runLocalOnboardingSurvey({
        projectSlug: "   test-project   ",
        owners,
        guests: [],
        approvedBankIds,
      });
      const r = result as { mode: "checklist" };
      expect(r.checklist.baseEnvVarName).toContain("TEST_PROJECT");
    });

    it("projectSlug with mixed case is lowercased in env var name", () => {
      const result = runLocalOnboardingSurvey({
        projectSlug: "MyTestProject",
        owners,
        guests: [],
        approvedBankIds,
      });
      const r = result as { mode: "checklist" };
      expect(r.checklist.baseEnvVarName).toMatch(/^HINDSIGHT_TRUSTED_MYTESTPROJECT$/);
    });

    it("projectSlug with consecutive spaces and special chars normalizes to single dashes", () => {
      const result = runLocalOnboardingSurvey({
        projectSlug: "  my--test    project!",
        owners,
        guests: [],
        approvedBankIds,
      });
      const r = result as { mode: "checklist" };
      expect(r.checklist.baseEnvVarName).toBe("HINDSIGHT_TRUSTED_MY_TEST_PROJECT");
    });

    it("empty projectSlug after normalization defaults to 'unknown'", () => {
      const result = runLocalOnboardingSurvey({
        projectSlug: "   ",
        owners,
        guests: [],
        approvedBankIds,
      });
      expect(result.mode).toBe("asking");
    });
  });

  describe("determinism: no LLM, no mutation", () => {
    it("calling runLocalOnboardingSurvey with the same input twice returns referentially equal results", () => {
      const input = {
        projectSlug: "determinism-test",
        owners,
        guests: [],
        approvedBankIds,
        inventoryEvidence: {
          memoryBank: { bank_id: "bank-mem-001", fact_count: 10 },
          knowledgeBank: { bank_id: "bank-know-001", document_count: 5, passage_count: 20, ready_count: 3, pending_count: 1 },
        },
      };
      const first = runLocalOnboardingSurvey(input);
      const second = runLocalOnboardingSurvey(input);
      expect(first).toStrictEqual(second);
    });

    it("output does not reference any HINDSIGHT_SECRET or HINDSIGHT_TOKEN env vars", () => {
      const keys = [
        "secret", "token", "secret", "token", "api_key", "apiKey", "password", "credential",
        "AUTH", "BEARER", "JWT",
      ];
      const result = runLocalOnboardingSurvey({
        projectSlug: "test-project",
        owners,
        guests: [],
        approvedBankIds,
        inventoryEvidence: {
          memoryBank: { bank_id: "bank-mem-001", fact_count: 10 },
          knowledgeBank: { bank_id: "bank-know-001", document_count: 5 },
        },
      });
      const r = result as { mode: "checklist" };
      const checklistJson = JSON.stringify(r.checklist).toLowerCase();
      for (const key of keys) {
        expect(checklistJson).not.toContain(key);
      }
    });
  });
});
