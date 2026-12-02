import { describe, expect, it } from "vitest";
import { defineCommand, generateCompletions } from "../src/index.ts";
import type { Shell } from "../src/index.ts";

const main = defineCommand({
  meta: { name: "mycli", description: "My CLI" },
  args: {
    verbose: { type: "boolean", alias: "v", description: "Verbose output" },
    output: { type: "string", alias: ["o"], description: "Output file" },
    level: { type: "enum", options: ["info", "warn"], description: "Log level" },
    file: { type: "positional", description: "Input file" },
  },
  subCommands: {
    build: defineCommand({
      meta: { name: "build", description: "Build the project" },
    }),
    dev: defineCommand({ meta: { name: "dev" } }),
    secret: defineCommand({ meta: { name: "secret", hidden: true } }),
  },
});

describe("generateCompletions", () => {
  it("generates a bash completion script", async () => {
    const script = await generateCompletions(main, "bash");

    expect(script).toContain("# bash completion for mycli");
    expect(script).toContain("complete -F _mycli_completions mycli");
    expect(script).toContain("build");
    expect(script).toContain("dev");
    expect(script).not.toContain("secret");
    expect(script).toContain("--verbose");
    expect(script).toContain("-v");
    expect(script).toContain("--output");
    expect(script).toContain("-o");
  });

  it("generates a zsh completion script", async () => {
    const script = await generateCompletions(main, "zsh");

    expect(script.startsWith("#compdef mycli")).toBe(true);
    expect(script).toContain("_arguments");
    expect(script).toContain("'build:Build the project'");
    expect(script).toContain("--verbose");
    expect(script).toContain("[Verbose output]");
  });

  it("generates a fish completion script", async () => {
    const script = await generateCompletions(main, "fish");

    expect(script).toContain("# fish completion for mycli");
    expect(script).toContain("complete -c mycli -f");
    expect(script).toContain('__fish_use_subcommand" -a "build"');
    expect(script).toContain("-l verbose");
    expect(script).toContain("-s v");
    expect(script).toContain("-d 'Verbose output'");
  });

  it("omits hidden subcommands from every shell", async () => {
    for (const shell of ["bash", "zsh", "fish"] as Shell[]) {
      const script = await generateCompletions(main, shell);
      expect(script).not.toContain("secret");
    }
  });

  it("supports resolvable meta and subcommands", async () => {
    const lazy = defineCommand({
      meta: () => ({ name: "lazy" }),
      subCommands: async () => ({
        run: defineCommand({ meta: { name: "run" } }),
      }),
    });

    const script = await generateCompletions(lazy, "bash");
    expect(script).toContain("lazy_completions");
    expect(script).toContain("run");
  });

  it("works without subcommands or options", async () => {
    const bare = defineCommand({ meta: { name: "bare" } });
    const script = await generateCompletions(bare, "bash");

    expect(script).toContain("complete -F _bare_completions bare");
  });

  it("throws for an unsupported shell", async () => {
    await expect(generateCompletions(main, "powershell" as Shell)).rejects.toThrow(
      "Unsupported shell",
    );
  });
});
