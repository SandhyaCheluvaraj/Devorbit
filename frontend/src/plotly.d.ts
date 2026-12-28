declare module "plotly.js-dist-min" {
  export function newPlot(
    node: HTMLElement,
    data: unknown[],
    layout: object,
    config: object,
  ): Promise<unknown>;
  const plot: { newPlot: typeof newPlot; purge: typeof purge };
  export default plot;
  export function purge(node: HTMLElement): void;
}
