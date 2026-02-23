export function HeatmapPlaceholder() {
  return (
    <div className="card" style={{ gridColumn: 'span 8', minHeight: 340 }}>
      <h3>National Migration Flow Map</h3>
      <p className="subtle">Leaflet/Mapbox integration point for animated corridor vectors and seasonal flow layers.</p>
      <div style={{ height: 260, borderRadius: 12, background: 'linear-gradient(135deg, #17213a, #243b77)', display: 'grid', placeItems: 'center', color: '#c7d6ff' }}>
        Animated Mobility Heatmap Canvas
      </div>
    </div>
  );
}
