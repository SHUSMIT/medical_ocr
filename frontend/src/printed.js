import { createWorker } from "tesseract.js";
import workerPath from "tesseract.js/dist/worker.min.js?url";
import corePath from "tesseract.js-core/tesseract-core-simd-lstm.wasm.js?url";
import data from "@tesseract.js-data/eng/4.0.0/eng.traineddata.gz?url";
import pdfWorker from "pdfjs-dist/build/pdf.worker.min.mjs?url";

export async function printedEnglish(file, status) {
  const worker = await createWorker("eng", 1, {
    workerPath,
    corePath,
    langPath: new URL(".", new URL(data, location.href)).href,
    cacheMethod: "none",
  });
  try {
    if (file.type !== "application/pdf")
      return (await worker.recognize(file)).data.text;
    const pdf = await import("pdfjs-dist");
    pdf.GlobalWorkerOptions.workerSrc = pdfWorker;
    const loading = pdf.getDocument({
      data: await file.arrayBuffer(),
      isEvalSupported: false,
    });
    const doc = await loading.promise;
    try {
      let text = "";
      for (let n = 1; n <= doc.numPages; n++) {
        status("Reading page " + n + " of " + doc.numPages);
        const page = await doc.getPage(n);
        const box = page.getViewport({ scale: 1 });
        const viewport = page.getViewport({
          scale: 1650 / Math.max(box.width, box.height),
        });
        const canvas = document.createElement("canvas");
        canvas.width = viewport.width;
        canvas.height = viewport.height;
        await page.render({ canvasContext: canvas.getContext("2d"), viewport })
          .promise;
        text += (await worker.recognize(canvas)).data.text + "\n";
        page.cleanup();
      }
      return text;
    } finally {
      await loading.destroy();
    }
  } finally {
    await worker.terminate();
  }
}


