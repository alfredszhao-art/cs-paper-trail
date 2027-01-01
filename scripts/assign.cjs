#!/usr/bin/env node
// One bounded batch, JSONL on stdout. No executing code or posting to GitHub.
"use strict";
const {readFile} = require("node:fs/promises");
const {parseArgs} = require("node:util");
const tasks = require("../website/tasks.js");
async function main() {
  const {values: opt} = parseArgs({options: {
    mode: {type:"string", default:"read"}, venue: {type:"string"},
    count: {type:"string", default:"1"}, part: {type:"string", default:"1/1"},
    data: {type:"string"}, offline: {type:"boolean"}, en: {type:"boolean"}, help: {type:"boolean"}
  }});
  if (opt.help) {
    console.error("node scripts/assign.cjs [--mode read|cpu|gpu] [--count 1..5] [--venue ICML] [--part 1/4] [--en] [--data _site/data/participation.json] [--offline]");
    return;
  }
  if (!/^[1-9]\d*\/[1-9]\d*$/.test(opt.part)) throw Error("Use --part i/n, starting with 1/1");
  const [part, parts] = opt.part.split("/").map(Number);
  const data = opt.data || (opt.offline && "_site/data/participation.json");
  const rows = data ? JSON.parse(await readFile(data, "utf8")) :
    await tasks.get(tasks.site + "data/participation.json");
  const recent = opt.offline ? [] : await tasks.recent();
  const pool = tasks.eligible(rows, {...opt, part, parts}, tasks.claimed(recent), tasks.reported(recent));
  const selected = tasks.pick(pool, Number(opt.count));
  if (!selected.length) throw Error("No matching priority tasks. Try another venue or partition.");
  if (opt.offline) console.error("Offline sample only. Public claims have not been checked.");
  console.error("Not reserved. Confirm on GitHub before starting a costly run:\n" + tasks.claimURL(selected));
  for (const row of selected) console.log(JSON.stringify(tasks.task(row, opt.mode, opt.en)));
}
main().catch(e => { console.error(e.message); process.exitCode = 1; });
