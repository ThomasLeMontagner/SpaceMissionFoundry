import { useState } from "react";
import { download, fetchExport } from "./api";

export default function InterfaceDocument({
  missionId,
  revision,
}: {
  missionId: string;
  revision: number;
}) {
  const path = `/missions/${missionId}/interface-control?revision=${revision}`;
  const [preview, setPreview] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function openDocument(action: "preview" | "download") {
    setLoading(true);
    setError("");
    try {
      if (action === "download") {
        await download(path, "html", `interface-control-r${revision}.html`);
      } else {
        const response = await fetchExport(path);
        setPreview(await response.text());
      }
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="icd" aria-label="Interface control document">
      <h3>
        Interface control document{" "}
        <span className="badge">Draft · r{revision}</span>
      </h3>
      <p>
        Accepted interfaces, recorded checks and open review items. Download the
        HTML file to print or save as PDF.
      </p>
      <div className="actions">
        <button
          className="secondary"
          disabled={loading}
          aria-expanded={!!preview}
          onClick={() =>
            preview ? setPreview("") : void openDocument("preview")
          }
        >
          {preview ? "Hide preview" : "Preview ICD"}
        </button>
        <button
          disabled={loading}
          onClick={() => void openDocument("download")}
        >
          Download ICD (HTML)
        </button>
      </div>
      {loading && <p role="status">Preparing document…</p>}
      {error && (
        <p className="notice" role="alert">
          {error}
        </p>
      )}
      {preview && (
        <iframe
          title="Interface control document preview"
          sandbox=""
          srcDoc={preview}
        />
      )}
    </section>
  );
}
