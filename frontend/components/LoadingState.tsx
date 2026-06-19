"use client";

export default function LoadingState() {
  return (
    <div className="min-h-[60vh] flex flex-col items-center justify-center gap-8">
      {/* Animated terminal loader */}
      <div className="relative">
        <div className="w-16 h-16 border border-border rounded-sm relative overflow-hidden">
          {/* Corner accents */}
          <div className="absolute top-0 left-0 w-2 h-2 border-t border-l border-gold/40" />
          <div className="absolute top-0 right-0 w-2 h-2 border-t border-r border-gold/40" />
          <div className="absolute bottom-0 left-0 w-2 h-2 border-b border-l border-gold/40" />
          <div className="absolute bottom-0 right-0 w-2 h-2 border-b border-r border-gold/40" />

          {/* Scanning animation */}
          <div className="absolute inset-0 flex items-center justify-center">
            <div className="w-8 h-8 border border-gold/30 rounded-sm animate-spin" style={{ animationDuration: "3s" }} />
          </div>
          <div className="absolute inset-0 flex items-center justify-center">
            <div className="w-4 h-4 bg-gold/20 rounded-sm animate-pulse" />
          </div>
        </div>
      </div>

      <div className="flex flex-col items-center gap-3">
        <div className="flex items-center gap-2">
          <span className="font-body text-xs text-gold tracking-wider">LOADING</span>
          <span className="font-body text-xs text-gold-dim animate-pulse">...</span>
        </div>
        <div className="flex gap-1">
          {[0, 1, 2, 3, 4].map((i) => (
            <div
              key={i}
              className="w-6 h-1 bg-border rounded-full overflow-hidden"
            >
              <div
                className="h-full bg-gold/60 rounded-full"
                style={{
                  width: "100%",
                  animation: `shimmer 1.5s ease-in-out ${i * 0.15}s infinite`,
                  transformOrigin: "left",
                }}
              />
            </div>
          ))}
        </div>
        <p className="font-body text-2xs text-text-dim tracking-wider mt-1">
          Fetching editorial data...
        </p>
      </div>
    </div>
  );
}
