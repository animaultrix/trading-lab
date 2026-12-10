import { spawn, type ChildProcess } from "node:child_process";
import { randomUUID } from "node:crypto";
import { readFile, readdir, realpath, stat } from "node:fs/promises";
import { join, resolve, dirname } from "node:path";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";
const root = resolve(process.cwd(), "..");
const runs = join(root, "engine", "runs");
const files = new Set(["backtest.json", "study.json", "report.html", "results.csv",
  "ranking.csv", "curves.csv", "trades.csv", "orders.csv", "experiment.zip", "mayer_reference.json"]);
type Job = { status: string; log: string; child: ChildProcess; result?: unknown };
const globalJobs = globalThis as typeof globalThis & { tradingLabJobs?: Map<string, Job> };
const jobs = globalJobs.tradingLabJobs ??= new Map();
const validId = (id: string) => /^[\w-]{1,80}$/.test(id);
const respond = (data: unknown, status = 200) => Response.json(data, { status });
const failed = (message: string, status = 400) => respond({ error: message }, status);

function local(req: Request) {
  const host = new URL(req.url);
  const origin = req.headers.get("origin");
  return ["localhost", "127.0.0.1", "[::1]"].includes(host.hostname) &&
    (!origin || new URL(origin).host === new URL(req.url).host ||
      origin === `http://${req.headers.get("host")}`) &&
    req.headers.get("sec-fetch-site") !== "cross-site";
}

function execute(command: string, payload: unknown) {
  const child = spawn("python3", ["-m", "engine.workbench", command], { cwd: root });
  const job: Job = { child, status: "running", log: "" };
  let output = "";
  const timeout = setTimeout(() => {
    job.log += "\nTiempo máximo alcanzado";
    child.kill();
  }, 20 * 60 * 1000);
  child.stdout.on("data", (chunk) => { output = (output + chunk).slice(-1_000_000); });
  child.stderr.on("data", (chunk) => { job.log = (job.log + chunk).slice(-18_000); });
  child.stdin.on("error", () => {});
  child.stdin.end(JSON.stringify(payload));
  const done = new Promise<Job>((complete) => {
    child.on("error", (error) => { job.log += error.message; });
    child.on("close", (code) => {
      clearTimeout(timeout);
      if (job.status !== "cancelled") {
        job.status = code === 0 ? "done" : "failed";
        if (code === 0) {
          try { job.result = JSON.parse(output); }
          catch { job.status = "failed"; }
        }
      }
      complete(job);
    });
  });
  return { job, done };
}

export async function GET(req: Request) {
  if (!local(req)) return failed("Solo acceso local", 403);
  const query = new URL(req.url).searchParams;
  const id = query.get("id") ?? "";
  const action = query.get("action");
  try {
    if (action === "job") {
      const job = jobs.get(id);
      return job ? respond({ status: job.status, log: job.log, result: job.result }) : failed("Trabajo no encontrado", 404);
    }
    if (action === "catalog" || action === "datasets") {
      const job = await execute(action, {}).done;
      return job.status === "done" ? respond(job.result) : failed(job.log, 500);
    }
    if (action === "file") {
      const file = query.get("file") ?? "";
      if (!validId(id) || !files.has(file)) return failed("Archivo inválido");
      const path = await realpath(join(runs, id, file));
      if (dirname(path) !== join(await realpath(runs), id)) return failed("Archivo inválido");
      const type = file.endsWith(".json") ? "application/json" :
        file.endsWith(".html") ? "text/html" : file.endsWith(".zip") ? "application/zip" : "text/csv";
      return new Response(new Uint8Array(await readFile(path)), {
        headers: { "Content-Type": type, "X-Content-Type-Options": "nosniff",
          "Content-Security-Policy": "sandbox; default-src 'none'; style-src 'unsafe-inline'",
          ...(query.has("download") ? { "Content-Disposition": `attachment; filename="${file}"` } : {}) },
      });
    }
    const entries = await readdir(runs, { withFileTypes: true }).catch(() => []);
    const saved = await Promise.all(entries.filter((entry) => entry.isDirectory() && validId(entry.name)).map(async ({ name }) => {
      const dir = join(runs, name);
      const config = await readFile(join(dir, "study.json"), "utf8").then(JSON.parse).catch(() => null);
      if (!config) return null;
      const available = (await readdir(dir)).filter((file) => files.has(file));
      if (!available.includes("backtest.json") && !available.includes("report.html")) return null;
      return { id: name, config, files: available, updated: (await stat(dir)).mtimeMs };
    }));
    return respond(saved.filter((entry) => entry !== null).sort((a, b) => b.updated - a.updated));
  } catch {
    return failed("Archivo o resultado no disponible", 404);
  }
}

export async function POST(req: Request) {
  if (!local(req)) return failed("Solo acceso local", 403);
  if (!req.headers.get("content-type")?.startsWith("application/json")) return failed("Se esperaba JSON", 415);
  try {
    const body = await req.text();
    if (body.length > 120_000) return failed("Solicitud demasiado grande", 413);
    const { action, config, id } = JSON.parse(body);
    if (action === "cancel") {
      const job = jobs.get(id);
      if (!job || job.status !== "running") return failed("Trabajo inactivo", 409);
      job.status = "cancelled";
      job.child.kill();
      return respond({ status: job.status });
    }
    if (!["import", "pine", "download", "study", "backtest"].includes(action)) return failed("Acción inválida");
    if ([...jobs.values()].some((job) => job.status === "running")) return failed("Ya hay un trabajo en curso", 409);
    if (action === "import" || action === "pine") {
      const job = await execute(action, config).done;
      return job.status === "done" ? respond(job.result) : failed(job.log);
    }
    if (jobs.size >= 100) jobs.delete(jobs.keys().next().value!);
    const jobId = randomUUID();
    const { job } = execute(action, action === "download" ? config : { id: jobId, config });
    jobs.set(jobId, job);
    return respond({ id: jobId }, 202);
  } catch {
    return failed("Solicitud inválida");
  }
}
