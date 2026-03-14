import React, { useEffect, useRef } from 'react'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'

// Fix Leaflet default marker icons
delete L.Icon.Default.prototype._getIconUrl
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
})

export default function MapView({ lat, lng, zoom = 13, markerLabel }) {
  const mapRef = useRef(null)
  const instanceRef = useRef(null)
  const markerRef = useRef(null)

  useEffect(() => {
    if (!mapRef.current) return
    if (!instanceRef.current) {
      instanceRef.current = L.map(mapRef.current, {
        center: [lat, lng],
        zoom,
        zoomControl: true,
      })
      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
        maxZoom: 19,
      }).addTo(instanceRef.current)
    }
    return () => {
      if (instanceRef.current) {
        instanceRef.current.remove()
        instanceRef.current = null
      }
    }
  }, [])

  useEffect(() => {
    if (!instanceRef.current) return
    instanceRef.current.setView([lat, lng], zoom)
    if (markerRef.current) {
      markerRef.current.remove()
    }
    if (markerLabel) {
      markerRef.current = L.marker([lat, lng])
        .addTo(instanceRef.current)
        .bindPopup(`<strong>${markerLabel}</strong>`)
        .openPopup()
    }
  }, [lat, lng, zoom, markerLabel])

  return <div ref={mapRef} style={{ width: '100%', height: '100%', minHeight: '300px' }} />
}
