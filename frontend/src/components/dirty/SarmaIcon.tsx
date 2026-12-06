import sarma from '../../assets/sarma.svg';

/** O sarma gătită: iconița pentru Quantum Sarmale RNG. */
export default function SarmaIcon({ size = 28 }: { size?: number }) {
  return <img src={sarma} alt="" aria-hidden="true" className="dirty-sarma-icon" width={size} height={Math.round(size * 0.675)} />;
}
