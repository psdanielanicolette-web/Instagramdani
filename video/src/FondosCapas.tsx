import React from "react";
import { AbsoluteFill, Composition } from "remotion";
import { FondoCocinaDetalle } from "./reel/FondoCocinaDetalle";
import {
  Estatico,
  type ModoCapa,
  FondoCocinaAmplia,
  FondoDormitorioArriba,
  FondoDormitorioLado,
  FondoVentanaGrande,
  PrimerPlanoDormitorio,
  FondoComedorNoche,
  PrimerPlanoPuerta,
  FondoCafeManana,
} from "./reel/LineArt";
import { H, W } from "./reel/tokens";

// Exporta cada fondo como capas para HyperFrames:
//   modo "base" → el fondo quieto · modo "cortina"/"planta"/"sol"/"pano" → solo ese elemento
//   sobre el fondo (tools/capas_hf.py lo recorta comparando contra "base")
const FONDOS: Record<string, React.FC> = {
  cama: FondoDormitorioArriba,
  borde: FondoDormitorioLado,
  cocina: () => <FondoCocinaDetalle pisoY={1736} />,
  amplia: FondoCocinaAmplia,
  ventana: FondoVentanaGrande,
  primerplano: PrimerPlanoDormitorio,
  comedor: FondoComedorNoche,
  primerplano_puerta: PrimerPlanoPuerta,
  cafe: FondoCafeManana,
};

type Props = { fondo: string; modo: ModoCapa };
const Capa: React.FC<Props> = ({ fondo, modo }) => {
  const F = FONDOS[fondo];
  return (
    <Estatico.Provider value={modo}>
      <AbsoluteFill>
        <F />
      </AbsoluteFill>
    </Estatico.Provider>
  );
};

export const FondosCapas: React.FC = () => (
  <Composition id="FondoCapa" component={Capa} durationInFrames={1} fps={30} width={W} height={H} defaultProps={{ fondo: "cama", modo: "base" } as Props} />
);
