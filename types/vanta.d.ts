// Vanta ships no TypeScript types. Load effects in the browser only (useEffect + dynamic import)
// and pass THREE in: `FOG({ el, THREE })`. Call destroy() on unmount.
declare module "vanta/dist/vanta.*.min" {
  interface VantaEffect {
    destroy(): void;
    resize(): void;
    setOptions(options: Record<string, unknown>): void;
  }
  const create: (options: { el: HTMLElement | string; THREE?: unknown; [key: string]: unknown }) => VantaEffect;
  export default create;
}
