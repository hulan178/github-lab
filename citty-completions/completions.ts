import { resolveArgs } from "./args.ts";
import type { CommandDef } from "./types.ts";
import { resolveValue, toArray } from "./_utils.ts";

export type Shell = "bash" | "zsh" | "fish";

type OptionInfo = {
  name: string;
  alias: string[];
  description?: string;
  type?: string;
};

type SubCommandInfo = {
  name: string;
  description?: string;
};

function sanitize(value: string): string {
  return value.replace(/\s+/g, " ").replace(/'/g, "'\\''").trim();
}

async function collect(cmd: CommandDef<any>) {
  const meta = await resolveValue(cmd.meta || {});
  const name = meta.name || "cli";
  const args = resolveArgs(await resolveValue(cmd.args || {}));

  const options: OptionInfo[] = [];
  const positionals: string[] = [];

  for (const arg of args) {
    if (arg.type === "positional") {
      positionals.push(arg.name);
    } else {
      options.push({
        name: arg.name,
        alias: toArray(arg.alias),
        description: arg.description,
        type: arg.type,
      });
    }
  }

  const subCommands: SubCommandInfo[] = [];
  const subDefs = (await resolveValue(cmd.subCommands || {})) as Record<string, any>;
  for (const [key, value] of Object.entries(subDefs || {})) {
    const sub = await resolveValue(value);
    const subMeta = await resolveValue(sub.meta || {});
    if (subMeta.hidden) continue;
    subCommands.push({
      name: subMeta.name || key,
      description: subMeta.description,
    });
  }

  return { name, options, positionals, subCommands };
}

function optionWords(options: OptionInfo[]): string[] {
  const words: string[] = [];
  for (const option of options) {
    words.push(`--${option.name}`);
    for (const alias of option.alias) {
      words.push(`-${alias}`);
    }
  }
  return words;
}

function bashCompletion(
  name: string,
  options: OptionInfo[],
  subCommands: SubCommandInfo[],
): string {
  const fn = `_${name.replace(/[^a-zA-Z0-9_]/g, "_")}_completions`;
  const words = [...subCommands.map((command) => command.name), ...optionWords(options)].join(" ");

  return `# bash completion for ${name}
${fn}()
{
  local cur
  cur="\${COMP_WORDS[COMP_CWORD]}"
  local words="${words}"
  COMPREPLY=( $(compgen -W "\${words}" -- "\${cur}") )
  return 0
}
complete -F ${fn} ${name}
`;
}

function zshCompletion(name: string, options: OptionInfo[], subCommands: SubCommandInfo[]): string {
  const fn = `_${name.replace(/[^a-zA-Z0-9_]/g, "_")}_completions`;
  const commandLines = subCommands
    .map((command) => `    '${command.name}:${sanitize(command.description || "")}'`)
    .join("\n");

  const optionLines = options
    .map((option) => {
      const desc = sanitize(option.description || "");
      const aliases = option.alias.map((alias) => `-${alias}`).join(" ");
      const names = [`--${option.name}`, ...option.alias.map((a) => `-${a}`)].join(" ");
      const exclusion = aliases ? `(${names})` : "";
      return `    '${exclusion}${names.replace(/ /g, "|")}[${desc}]'`;
    })
    .join("\n");

  return `#compdef ${name}

${fn}()
{
  local -a commands
  commands=(
${commandLines}
  )

  _arguments \\
${optionLines}
    '1: :->cmds' \\
    '*:: :->args'

  case $state in
    cmds) _describe 'command' commands ;;
  esac
}

${fn} "$@"
`;
}

function fishCompletion(
  name: string,
  options: OptionInfo[],
  subCommands: SubCommandInfo[],
): string {
  const lines = [`# fish completion for ${name}`, `complete -c ${name} -f`];

  for (const command of subCommands) {
    const desc = command.description ? ` -d '${sanitize(command.description)}'` : "";
    lines.push(`complete -c ${name} -n "__fish_use_subcommand" -a "${command.name}"${desc}`);
  }

  for (const option of options) {
    const desc = option.description ? ` -d '${sanitize(option.description)}'` : "";
    lines.push(`complete -c ${name} -l ${option.name}${desc}`);
    for (const alias of option.alias) {
      lines.push(`complete -c ${name} -s ${alias}${desc}`);
    }
  }

  return `${lines.join("\n")}\n`;
}

/**
 * Generate a shell completion script for a citty command definition.
 *
 * ```ts
 * const script = await generateCompletions(main, "bash");
 * ```
 */
export async function generateCompletions(cmd: CommandDef<any>, shell: Shell): Promise<string> {
  const { name, options, subCommands } = await collect(cmd);

  switch (shell) {
    case "bash":
      return bashCompletion(name, options, subCommands);
    case "zsh":
      return zshCompletion(name, options, subCommands);
    case "fish":
      return fishCompletion(name, options, subCommands);
    default:
      throw new Error(`Unsupported shell: ${shell satisfies never}`);
  }
}
