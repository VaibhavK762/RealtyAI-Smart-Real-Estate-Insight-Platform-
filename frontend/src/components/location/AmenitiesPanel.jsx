import { useState } from 'react'
import Spinner from '../common/Spinner'
import DetectionCanvas from '../satellite/DetectionCanvas'
import SatelliteResult from '../satellite/SatelliteResult'

const RADIUS_OPTIONS = [
  { value: 500,  label: '500m' },
  { value: 1000, label: '1km'  },
  { value: 2000, label: '2km'  },
  { value: 5000, label: '5km'  },
]

const CATEGORY_ICONS = {
  Hospital: '🏥', Clinic: '🏥', School: '🏫', University: '🎓',
  Supermarket: '🛒', Bank: '🏦', Pharmacy: '💊', Park: '🌳',
  Airport: '✈️', 'Fuel Station': '⛽', Restaurant: '🍽️',
  Cafe: '☕', 'Bus Station': '🚌',
}

const CATEGORY_GROUPS = [
  { id: 'ALL', label: 'All Amenities', icon: '📍' },
  { id: 'Healthcare', label: 'Healthcare', icon: '🏥', cats: ['Hospital', 'Clinic', 'Pharmacy'] },
  { id: 'Education', label: 'Education', icon: '🏫', cats: ['School', 'University'] },
  { id: 'Shopping', label: 'Shopping & Banking', icon: '🛒', cats: ['Supermarket', 'Bank', 'Pharmacy'] },
  { id: 'Leisure', label: 'Parks & Recreation', icon: '🌳', cats: ['Park', 'Restaurant', 'Cafe'] },
  { id: 'Transit', label: 'Transit & Services', icon: '🚌', cats: ['Airport', 'Bus Station', 'Fuel Station'] },
]

function distLabel(m) {
  return m < 1000 ? `${m}m` : `${(m / 1000).toFixed(1)}km`
}

export default function AmenitiesPanel({
  selectedArea, amenities, amenityRadius, onRadiusChange, isLoadingAmenities,
  liveabilityScore = 80, liveabilityRating = 'Very Walkable',
  prediction, previewUrl, isPredicting,
}) {
  const [activeTab, setActiveTab] = useState('ALL')
  const [searchFilter, setSearchFilter] = useState('')

  // Filter amenities by selected category tab & search query
  const filteredAmenities = (amenities ?? []).filter((a) => {
    const matchesSearch = !searchFilter || a.name.toLowerCase().includes(searchFilter.toLowerCase())
    if (!matchesSearch) return false

    if (activeTab === 'ALL') return true
    const group = CATEGORY_GROUPS.find((g) => g.id === activeTab)
    return group?.cats ? group.cats.includes(a.category) : true
  })

  // Group filtered amenities by category
  const grouped = filteredAmenities.reduce((acc, a) => {
    ;(acc[a.category] = acc[a.category] ?? []).push(a)
    return acc
  }, {})

  // Score color gauge logic
  const scoreColor = liveabilityScore >= 85
    ? 'text-emerald-600 bg-emerald-50 border-emerald-200'
    : liveabilityScore >= 70
    ? 'text-blue-600 bg-blue-50 border-blue-200'
    : liveabilityScore >= 50
    ? 'text-amber-600 bg-amber-50 border-amber-200'
    : 'text-slate-600 bg-slate-50 border-slate-200'

  const progressBg = liveabilityScore >= 85
    ? 'bg-emerald-500'
    : liveabilityScore >= 70
    ? 'bg-blue-500'
    : liveabilityScore >= 50
    ? 'bg-amber-500'
    : 'bg-slate-400'

  return (
    <div className="space-y-4">

      {/* Area header + Liveability Score & radius selector */}
      <div className="bg-white rounded-2xl shadow-card border border-slate-200 p-5 space-y-4">
        
        {/* Header row */}
        <div className="flex items-start justify-between">
          <div>
            <h3 className="text-base font-semibold text-slate-800">{selectedArea.name}</h3>
            <p className="text-xs text-slate-500 font-mono mt-0.5">
              {selectedArea.lat.toFixed(5)}, {selectedArea.lon.toFixed(5)}
            </p>
          </div>
          <span className="text-xs bg-blue-50 text-blue-700 px-2.5 py-1 rounded-full font-medium shrink-0">
            {distLabel(selectedArea.distance_m)} from center
          </span>
        </div>

        {/* Liveability Score Gauge */}
        <div className={`p-4 rounded-xl border ${scoreColor} flex items-center justify-between`}>
          <div>
            <p className="text-xs font-semibold uppercase tracking-wider opacity-80">Liveability Index</p>
            <p className="text-sm font-bold mt-0.5">{liveabilityRating}</p>
          </div>
          <div className="flex items-center gap-3">
            <div className="text-right">
              <span className="text-2xl font-black">{liveabilityScore}</span>
              <span className="text-xs opacity-70"> / 100</span>
            </div>
            <div className="w-12 h-2 rounded-full bg-black/10 overflow-hidden">
              <div className={`h-full ${progressBg}`} style={{ width: `${liveabilityScore}%` }} />
            </div>
          </div>
        </div>

        {/* Radius selector */}
        <div>
          <p className="text-xs text-slate-500 mb-2 font-medium">Show amenities within radius</p>
          <div className="flex gap-2 flex-wrap">
            {RADIUS_OPTIONS.map(({ value, label }) => (
              <button
                key={value}
                onClick={() => onRadiusChange(value)}
                className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-colors ${
                  amenityRadius === value
                    ? 'bg-blue-600 text-white shadow-sm'
                    : 'bg-slate-100 text-slate-600 hover:bg-blue-100 hover:text-blue-700'
                }`}
              >
                {label}
              </button>
            ))}
          </div>
        </div>

      </div>

      {/* Prediction result */}
      {isPredicting && (
        <div className="bg-white rounded-2xl border border-slate-200 p-8 flex flex-col items-center gap-3">
          <Spinner size="lg" />
          <p className="text-sm text-slate-500">Analyzing satellite imagery…</p>
        </div>
      )}

      {prediction && !isPredicting && (
        <>
          {previewUrl && (
            <div className="bg-white rounded-2xl border border-slate-200 p-4">
              <p className="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-3">
                Detection Preview
              </p>
              <DetectionCanvas imageUrl={previewUrl} detections={prediction.detections} />
            </div>
          )}
          <SatelliteResult prediction={prediction} />
        </>
      )}

      {/* Amenities Panel */}
      <div className="bg-white rounded-2xl shadow-card border border-slate-200 p-5 space-y-4">
        
        <div className="flex items-center justify-between">
          <h4 className="text-sm font-semibold text-slate-800">Nearby Amenities</h4>
          {amenities !== null && (
            <span className="text-xs bg-slate-100 text-slate-600 px-2 py-0.5 rounded-md font-medium">
              {filteredAmenities.length} of {amenities.length} found
            </span>
          )}
        </div>

        {/* Category filter pills */}
        <div className="flex gap-1.5 overflow-x-auto pb-1 no-scrollbar">
          {CATEGORY_GROUPS.map((g) => (
            <button
              key={g.id}
              onClick={() => setActiveTab(g.id)}
              className={`px-2.5 py-1 rounded-lg text-xs font-medium shrink-0 transition-colors flex items-center gap-1 ${
                activeTab === g.id
                  ? 'bg-slate-900 text-white'
                  : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
              }`}
            >
              <span>{g.icon}</span>
              <span>{g.label}</span>
            </button>
          ))}
        </div>

        {/* Search inside amenities */}
        {amenities?.length > 0 && (
          <div className="relative">
            <input
              type="text"
              placeholder="Search amenity by name..."
              value={searchFilter}
              onChange={(e) => setSearchFilter(e.target.value)}
              className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-1.5 text-xs focus:outline-none focus:border-blue-500"
            />
            {searchFilter && (
              <button
                onClick={() => setSearchFilter('')}
                className="absolute right-2.5 top-1.5 text-xs text-slate-400 hover:text-slate-600"
              >
                ✕
              </button>
            )}
          </div>
        )}

        {/* Amenities list content */}
        {isLoadingAmenities ? (
          <div className="flex items-center gap-2 py-8 justify-center">
            <Spinner size="sm" />
            <span className="text-xs text-slate-500">Loading amenities…</span>
          </div>
        ) : !amenities || amenities.length === 0 ? (
          <p className="text-xs text-slate-400 text-center py-6">
            No amenities found within {distLabel(amenityRadius)}.<br />
            Try increasing the radius option above.
          </p>
        ) : filteredAmenities.length === 0 ? (
          <p className="text-xs text-slate-400 text-center py-6">
            No matching amenities found for the selected filter.
          </p>
        ) : (
          <div className="space-y-4 pt-1">
            {Object.entries(grouped).map(([category, items]) => (
              <div key={category} className="border-b border-slate-100 pb-3 last:border-0 last:pb-0">
                <div className="flex items-center gap-2 mb-2">
                  <span className="text-sm">{CATEGORY_ICONS[category] ?? '📍'}</span>
                  <span className="text-xs font-semibold uppercase tracking-wider text-slate-600">
                    {category}
                  </span>
                  <span className="text-xs text-slate-400">({items.length})</span>
                </div>
                <div className="space-y-1.5 pl-6">
                  {items.slice(0, 6).map((item, i) => (
                    <div key={i} className="flex items-center justify-between text-xs group">
                      <span className="text-slate-700 truncate flex-1 mr-2 group-hover:text-blue-600 font-medium transition-colors">
                        {item.name}
                      </span>
                      <span className="text-slate-400 shrink-0 font-mono text-[11px] bg-slate-50 px-1.5 py-0.5 rounded border border-slate-100">
                        {distLabel(item.distance_m)}
                      </span>
                    </div>
                  ))}
                  {items.length > 6 && (
                    <p className="text-[11px] text-slate-400 font-medium pl-1">
                      +{items.length - 6} more in this category
                    </p>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

    </div>
  )
}
