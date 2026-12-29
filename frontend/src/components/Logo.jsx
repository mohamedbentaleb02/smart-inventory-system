export default function Logo({ size = 42 }) {
  return (
    <svg
      className="logo-mark"
      width={size}
      height={size}
      viewBox="0 0 64 64"
      aria-hidden="true"
    >
      <rect width="64" height="64" rx="16" fill="#0b3d3a" />
      <rect x="12" y="14" width="28" height="18" rx="4" fill="#f4d35e" />
      <rect x="24" y="26" width="28" height="18" rx="4" fill="#dca565" />
      <path d="M18 50h28" stroke="#f8fafc" strokeWidth="3" strokeLinecap="round" />
      <circle cx="22" cy="50" r="3" fill="#f8fafc" />
      <circle cx="42" cy="50" r="3" fill="#f8fafc" />
    </svg>
  );
}
