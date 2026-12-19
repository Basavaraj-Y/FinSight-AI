export default function AnalyticsStatus({ error, retry }) {
  return error ? (
    <p role="alert">
      {error} <button onClick={retry}>Retry</button>
    </p>
  ) : (
    <p role="status">Loading financial data…</p>
  );
}
