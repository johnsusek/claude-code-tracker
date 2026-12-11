import strings from "./strings.json";

let format = (text: string, values: Record<string, string | number>) => text.replace(/\{(\w+)\}/g, (match, name) => String(values[name] ?? match));

export { strings, format };
