import { createHash } from "node:crypto";

export interface MemoryBank {
  bank_id: string;
  name?: string;
  mission?: string;
  fact_count?: number;
  last_write_at?: string | null;
  [key: string]: unknown;
}

export interface KnowledgeBank {
  bank_id: string;
  document_count?: number;
  passage_count?: number;
  ready_count?: number;
  pending_count?: number;
  failed_count?: number;
  last_document_at?: string | null;
  [key: string]: unknown;
}

export interface InventoryEvidence {
  memoryBank?: MemoryBank;
  knowledgeBank?: KnowledgeBank;
}

export interface LocalOnboardingSurveyInput {
  projectSlug: string;
  owners: string[];
  guests: string[];
  approvedBankIds: string[];
  personalBankId?: string;
  inventoryEvidence?: InventoryEvidence;
}

export interface OnboardingQuestion {
  field: string;
  question: string;
  why: string;
  required: boolean;
}

export interface LocalOnboardingChecklist {
  baseEnvVarName: string;
  alternativeEnvVarName: string;
  bankConfigPath: string;
  memoryBankEnvVarName: string;
  knowledgeBankEnvVarName: string;
  memoryBankId?: string;
  knowledgeBankId?: string;
  memoryBankReady?: boolean;
  documentCount?: number;
  passageCount?: number;
  readyCount?: number;
  pendingCount?: number;
  personalBankId?: string;
  personalBankReady?: boolean;
  projectDirectiveIds?: string[];
  bestPracticeUrls: string[];
  warnings: string[];
}

export type SurveyResult =
  | { mode: "asking"; question: OnboardingQuestion; reCheck?: { field: string; value: unknown } }
  | { mode: "checklist"; checklist: LocalOnboardingChecklist; reCheck?: { field: string; value: unknown } };

function slug(value: string, maxLength = 80): string {
  const result = value.trim().toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
  return (result || "unknown").slice(0, maxLength);
}

function buildReCheck(field: string, value: unknown): { field: string; value: unknown } {
  return { field, value };
}

function defaultChecklist(projectSlug: string): LocalOnboardingChecklist {
  const slugBase = slug(projectSlug);
  const slugAlt = slug(`${slugBase}-trusted`);
  return {
    baseEnvVarName: `HINDSIGHT_TRUSTED_${slugBase.toUpperCase().replace(/-/g, "_")}`,
    alternativeEnvVarName: `HINDSIGHT_UNTRUSTED_${slugBase.toUpperCase().replace(/-/g, "_")}`,
    bankConfigPath: "HINDSIGHT_BANK_CONFIG",
    memoryBankEnvVarName: "HINDSIGHT_MEMORY_BANK_ID",
    knowledgeBankEnvVarName: "HINDSIGHT_KNOWLEDGE_BANK_ID",
    bestPracticeUrls: [],
    warnings: [],
  };
}

function buildChecklist(
  projectSlug: string,
  inventory: InventoryEvidence | undefined,
): LocalOnboardingChecklist {
  const cl = defaultChecklist(projectSlug);

  if (inventory?.memoryBank) {
    cl.memoryBankId = inventory.memoryBank.bank_id;
    cl.memoryBankReady = true;
    if (inventory.memoryBank.fact_count !== undefined) {
      cl.warnings.push(
        `Memory bank "${inventory.memoryBank.name ?? inventory.memoryBank.bank_id}" holds ${inventory.memoryBank.fact_count} facts.`,
      );
    }
  } else {
    cl.memoryBankReady = false;
  }

  if (inventory?.knowledgeBank) {
    cl.knowledgeBankId = inventory.knowledgeBank.bank_id;
    cl.documentCount = inventory.knowledgeBank.document_count;
    cl.passageCount = inventory.knowledgeBank.passage_count;
    cl.readyCount = inventory.knowledgeBank.ready_count;
    cl.pendingCount = inventory.knowledgeBank.pending_count;
  }

  return cl;
}

export function runLocalOnboardingSurvey(
  input: LocalOnboardingSurveyInput,
): SurveyResult {
  const { projectSlug, owners, guests, approvedBankIds, personalBankId, inventoryEvidence } = input;

  if (!projectSlug || projectSlug.trim() === "") {
    return {
      mode: "asking",
      question: {
        field: "projectSlug",
        question: `What is the project's identifier for this trust setup?`,
        why: "A project slug is needed to uniquely track this bank's trust configuration and scope.",
        required: true,
      },
    };
  }

  if (!owners || owners.length === 0) {
    return {
      mode: "asking",
      question: {
        field: "owners",
        question: `Who are the human owners (email addresses) with authority over this bank's trust decisions?`,
        why: "At least one human owner is required to make and audit trust decisions.",
        required: true,
      },
      reCheck: buildReCheck("projectSlug", projectSlug),
    };
  }

  const hasValidOwners = owners.length > 0 && owners.some((o) => o && o.includes("@"));
  const guestsHaveContext = guests.length > 0 || approvedBankIds.length > 0;

  if (!hasValidOwners && !guestsHaveContext) {
    return {
      mode: "asking",
      question: {
        field: "owners",
        question: `Please provide at least one valid owner email address, or confirm the guest access context is intentional.`,
        why: "Trust requires at minimum one validated owner or an explicit guest scope.",
        required: true,
      },
      reCheck: buildReCheck("projectSlug", projectSlug),
    };
  }

  if (approvedBankIds.length === 0) {
    return {
      mode: "asking",
      question: {
        field: "approvedBankIds",
        question: `Which bank ID(s) do the owners approve for this project's use within the trust boundary?`,
        why: "The trust list must be non-empty to enforce the approved-banks-only policy.",
        required: true,
      },
      reCheck: buildReCheck("projectSlug", projectSlug),
    };
  }

  if (!inventoryEvidence?.memoryBank && !inventoryEvidence?.knowledgeBank) {
    return {
      mode: "checklist",
      checklist: {
        ...buildChecklist(projectSlug, inventoryEvidence),
        warnings: ["No memory-bank or knowledge-bank inventory provided. Setup checklist is labels-only."],
      },
      reCheck: buildReCheck("approvedBankIds", approvedBankIds),
    };
  }

  const baseEnv = defaultChecklist(projectSlug).baseEnvVarName;
  const altEnv = defaultChecklist(projectSlug).alternativeEnvVarName;
  const finalWarnings: string[] = [];

  if (!inventoryEvidence?.memoryBank) {
    finalWarnings.push(
      "No memory bank detected in evidence. Evaluate whether a memory bank is needed for this project.",
    );
  }

  if (!inventoryEvidence?.knowledgeBank) {
    finalWarnings.push(
      "No knowledge bank detected in evidence. Evaluate whether a knowledge bank is needed for this project.",
    );
  }

  if (inventoryEvidence?.memoryBank && inventoryEvidence?.knowledgeBank) {
    const knownIds = new Set([
      inventoryEvidence.memoryBank.bank_id,
      inventoryEvidence.knowledgeBank.bank_id,
    ]);
    const missingInEvidence = approvedBankIds.filter((id) => !knownIds.has(id));
    if (missingInEvidence.length > 0) {
      return {
        mode: "checklist",
        checklist: {
          ...buildChecklist(projectSlug, inventoryEvidence),
          warnings: [`Some approved bank(s) are not present in current inventory: ${missingInEvidence.join(", ")}`],
        },
        reCheck: buildReCheck("approvedBankIds", approvedBankIds),
      };
    }
  }

  const cl = buildChecklist(projectSlug, inventoryEvidence);
  cl.warnings = [
    ...finalWarnings,
    baseEnv && baseEnv !== "" && baseEnv !== "HINDSIGHT_TRUSTED__UNKNOWN"
      ? `${baseEnv} is primary; use ${altEnv} as fallback if primary env is unset.`
      : "Set HINDSIGHT_TRUSTED_<PROJECT> or HINDSIGHT_UNTRUSTED_<PROJECT>.",
  ];

  return {
    mode: "checklist",
    checklist: cl,
    reCheck: buildReCheck("approvedBankIds", approvedBankIds),
  };
}
