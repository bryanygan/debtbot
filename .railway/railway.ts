import { defineRailway, github, project, service, volume } from "railway/iac";

// This repository manages only its own resources in the environment.
// See https://docs.railway.com/infrastructure-as-code#multi-repo-projects
export const partial = "worker";

export default defineRailway(() => {
  // Holds debt_data.json. Do not remove: it is the only copy of the debt history.
  const data = volume("data", { sizeMB: 5000, region: "us-east4-eqdc4a" });

  const worker = service("worker", {
    source: github("bryanygan/debtbot", { branch: "main", checkSuites: false }),
    build: { builder: "NIXPACKS" },
    start: "python bot.py",
    deploy: { restartPolicyType: "ON_FAILURE", restartPolicyMaxRetries: 10 },
    replicas: { "us-east4-eqdc4a": 1 },
    volumeMounts: { "/data": data },
  });

  return project("debt bot", {
    variables: { managed: false },
    resources: [data, worker],
  });
});
