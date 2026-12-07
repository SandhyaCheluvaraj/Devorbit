
const API_BASE_URL = "/api/knowledge";

export interface KnowledgeSource {
  id: string;
  title: string;
  source_type: "note" | "webpage" | "pdf";
  url: string | null;
}

export interface RetrievedSource {
  source_id: string;
  title: string;
  chunk_index: number;
  score: number;
  page_numbers?: number[];
}

export interface KnowledgeAnswer {
  answer: string;
  sources: RetrievedSource[];
  source_id: string;
  source_title: string;
  source_url: string | null;
  saved: boolean;
}

export interface UploadedNote {
  source_id: string;
  title: string;
  source_type: "note";
  saved: boolean;
  character_count: number;
}

export interface UploadedPdf {
  source_id: string;
  title: string;
  source_type: "pdf";
  saved: boolean;
  character_count: number;
  block_count: number;
}

async function parseResponse<T>(
  response: Response
): Promise<T> {
  if (!response.ok) {
    const error = await response.json().catch(() => null);

    throw new Error(
      error?.detail ?? "Something went wrong."
    );
  }

  return response.json() as Promise<T>;
}

export async function getKnowledgeSources() {
  const response = await fetch(
    `${API_BASE_URL}/sources`
  );

  return parseResponse<KnowledgeSource[]>(response);
}

export async function askSavedSource(
  sourceId: string,
  question: string
) {
  const response = await fetch(
    `${API_BASE_URL}/sources/ask`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        source_id: sourceId,
        question,
      }),
    }
  );

  return parseResponse<KnowledgeAnswer>(response);
}

export async function askWebpage(
  url: string,
  question: string,
  saveToKb = false
) {
  const response = await fetch(
    `${API_BASE_URL}/webpage/ask`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        url,
        question,
        save_to_kb: saveToKb,
      }),
    }
  );

  return parseResponse<KnowledgeAnswer>(response);
}

export async function uploadKnowledgeNote(
  file: File,
  saveToKb = true
) {
  const formData = new FormData();

  formData.append("file", file);
  formData.append(
    "save_to_kb",
    String(saveToKb)
  );

  const response = await fetch(
    `${API_BASE_URL}/notes/upload`,
    {
      method: "POST",
      body: formData,
    }
  );

  return parseResponse<UploadedNote>(response);
}

export async function uploadKnowledgePdf(
  file: File,
  saveToKb = true
) {
  const formData = new FormData();

  formData.append("file", file);
  formData.append(
    "save_to_kb",
    String(saveToKb)
  );

  const response = await fetch(
    `${API_BASE_URL}/pdf/upload`,
    {
      method: "POST",
      body: formData,
    }
  );

  return parseResponse<UploadedPdf>(response);
}
