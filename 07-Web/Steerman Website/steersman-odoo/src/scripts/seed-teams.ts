/**
 * Seed team collaboration into Odoo:
 *  - Discuss channels (discuss.channel) with messages, one per team.
 *  - To-Do tasks (project.task) under a "Steersman Operations" project — best
 *    effort (skipped if the Project app isn't installed).
 * Run:  npm run seed:teams
 *
 * Idempotent by channel name / project + task name.
 */
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { loadConfig } from "../odoo/config.js";
import { OdooClient, OdooError } from "../odoo/client.js";

const here = dirname(fileURLToPath(import.meta.url));
const data = JSON.parse(readFileSync(join(here, "../../../steersman-ops-demo/demo-data.json"), "utf8"));
const odoo = new OdooClient({ ...loadConfig(), timeoutMs: 120000 });

async function findId(model: string, domain: unknown[]): Promise<number | null> {
  const r = await odoo.searchRead<{ id: number }>(model, domain as never, { fields: ["id"], limit: 1 });
  return r[0]?.id ?? null;
}

async function seedDiscuss(): Promise<void> {
  let created = 0, skipped = 0, msgs = 0;
  for (const c of data.discuss) {
    const chName = `steersman-${c.name}`;
    let chId = await findId("discuss.channel", [["name", "=", chName]]);
    if (chId) { skipped++; }
    else {
      chId = await odoo.create("discuss.channel", { name: chName, description: c.desc, channel_type: "channel" });
      created++;
    }
    // post messages (idempotent-ish: only if channel is new)
    if (chId && !skipped) {
      for (const m of c.messages) {
        await odoo.execute("discuss.channel", "message_post", [[chId]], {
          body: `<b>${m.author}</b> · <span style="color:#888">${m.time}</span><br/>${m.text}`,
          message_type: "comment", subtype_xmlid: "mail.mt_comment",
        });
        msgs++;
      }
    }
  }
  console.log(`  Discuss channels : created ${created} · skipped ${skipped} · messages posted ${msgs}`);
}

async function seedTodos(): Promise<void> {
  try {
    // is Project installed?
    await odoo.searchCount("project.task", []);
  } catch {
    console.log("  To-Do (project.task): Project app not installed — skipped (dashboard shows samples).");
    return;
  }
  let projectId = await findId("project.project", [["name", "=", "Steersman Operations"]]);
  if (!projectId) projectId = await odoo.create("project.project", { name: "Steersman Operations" });

  // map stages best-effort
  const stages = await odoo.searchRead<{ id: number; name: string }>("project.task.type", [], { fields: ["id", "name"] });
  const stageId = (label: string): number | undefined => {
    const l = label.toLowerCase();
    const s = stages.find((x) => x.name.toLowerCase().includes(l === "to do" ? "to do" : l === "in progress" ? "progress" : "done"))
      || stages.find((x) => x.name.toLowerCase().includes(l.split(" ")[0]!));
    return s?.id;
  };

  let created = 0, skipped = 0;
  for (const t of data.todos) {
    if (await findId("project.task", [["name", "=", t.title], ["project_id", "=", projectId]])) { skipped++; continue; }
    const vals: Record<string, unknown> = { name: t.title, project_id: projectId, priority: t.priority === "High" ? "1" : "0" };
    const sid = stageId(t.stage); if (sid) vals.stage_id = sid;
    await odoo.create("project.task", vals);
    created++;
  }
  console.log(`  To-Do (project.task): created ${created} · skipped ${skipped} · project "Steersman Operations"`);
}

async function main(): Promise<void> {
  console.log("→ Seeding team collaboration (Discuss + To-Do)...\n");
  await seedDiscuss();
  await seedTodos();
  console.log("\n✅ Done.");
}

main().catch((err: unknown) => {
  if (err instanceof OdooError) { console.error("\n❌ Odoo error:", err.message); if (err.debug) console.error(err.debug); }
  else console.error("\n❌ Error:", err instanceof Error ? err.message : err);
  process.exit(1);
});
