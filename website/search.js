"use strict";

// Keep IDs as strings. A question search also covers answers on that question.
function postKeys(link) {
  const status = link.match(/^https?:\/\/(?:(?:www|mobile)\.)?(?:x|twitter)\.com\/(?:i\/web|\w+)\/status\/(\d+)(?=[/?#]|$)/i);
  if (status) return ["x/" + status[1]];
  const issue = link.match(/^https?:\/\/github\.com\/([\w.-]+\/[\w.-]+)\/issues\/(\d+)\/?(?:\?[^#]*)?(?:#(issuecomment-\d+))?$/i);
  if (issue) {
    const thread = "github/" + issue[1].toLowerCase() + "/" + issue[2];
    return issue[3] ? [thread + "#" + issue[3].toLowerCase(), thread] : [thread];
  }
  const zhihu = link.match(/^https?:\/\/(?:www\.)?zhihu\.com\/(?:question\/(\d+)(?:\/answer\/(\d+))?|(?:en\/)?answer\/(\d+))\/?(?:[?#].*)?$/i);
  if (!zhihu) return [];
  const [, question, answer, short] = zhihu;
  const keys = [];
  if (answer || short) keys.push("answer/" + (answer || short));
  if (question) keys.push("question/" + question);
  return keys;
}

function reportQuery(input, origin) {
  const query = input.trim().toLocaleLowerCase();
  const terms = query.split(/\s+/).filter(Boolean);
  const post = terms.length === 1 && postKeys(query)[0];

  function referencesPost(text) {
    for (const [link] of text.matchAll(/https?:\/\/[^"\s]+/gi)) {
      if (postKeys(link).includes(post)) return true;
    }
    return false;
  }

  function preferred(reports) {
    if (!origin && !terms.length) return null;
    const candidates = origin ? reports.filter(r => r.source === origin) : reports;
    // A post can be the main source of one report and a further link in another.
    if (post) {
      return candidates.find(r => postKeys(r.url)[0] === post)
        || candidates.find(r => postKeys(r.url).includes(post))
        || candidates.find(r => referencesPost(JSON.stringify(r)))
        || (origin ? candidates[0] : null);
    }
    let best = origin ? candidates[0] : null;
    let score = 0;
    for (const r of candidates) {
      const text = JSON.stringify(r).toLocaleLowerCase();
      const n = terms.filter(term => text.includes(term)).length;
      if (n > score) {
        best = r;
        score = n;
      }
    }
    return best;
  }

  const matches = post ? referencesPost : text => terms.every(term => text.includes(term));
  return {matches, preferred};
}
