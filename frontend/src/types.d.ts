declare module 'react-plotly.js' {
  import { Component } from 'react';
  import { Data, Layout, Config } from 'plotly.js';
  interface PlotParams {
    data: Data[];
    layout?: Partial<Layout>;
    config?: Partial<Config>;
    frames?: any[];
    style?: React.CSSProperties;
    className?: string;
    useResizeHandler?: boolean;
    onInitialized?: (figure: any) => void;
    onUpdate?: (figure: any) => void;
    onPurge?: (figure: any) => void;
    onError?: (err: Error) => void;
    onClick?: (event: any) => void;
    onClickAnnotation?: (event: any) => void;
    onAfterPlot?: () => void;
    onDeselect?: () => void;
    onDoubleClick?: () => void;
    onHover?: (event: any) => void;
    onUnhover?: (event: any) => void;
    onSelecting?: (event: any) => void;
    onSelected?: (event: any) => void;
    onRelayout?: (event: any) => void;
    onRelayouting?: (event: any) => void;
    onRestyle?: (event: any) => void;
    onRedraw?: () => void;
    onAnimated?: () => void;
    onAnimatingFrame?: (event: any) => void;
    onTransitioning?: (event: any) => void;
    onTransitionInterrupted?: (event: any) => void;
  }
  export default class Plot extends Component<PlotParams> {}
}
