import React from 'react';
import { Coffee, CakeSlice, Utensils, Hotel, IceCreamCone, Store, Sparkles } from 'lucide-react';
import { resolveMediaUrl } from '../services/api';

interface VenueImageProps {
  imageUrl?: string | null;
  name: string;
  category: string;
  className?: string;
  compact?: boolean;
}

const CATEGORY_THEME: Record<string, { bg: string; icon: React.ReactNode; accent: string }> = {
  Cafe: {
    bg: 'from-[#F6EFE6] to-[#EADACA]',
    icon: <Coffee className="w-8 h-8" />,
    accent: 'text-[#8C5A2B]',
  },
  Bakery: {
    bg: 'from-[#FCF0E6] to-[#F3DCC8]',
    icon: <CakeSlice className="w-8 h-8" />,
    accent: 'text-[#A05A2C]',
  },
  'Dessert Outlet': {
    bg: 'from-[#FBF1F0] to-[#F1DFDA]',
    icon: <IceCreamCone className="w-8 h-8" />,
    accent: 'text-[#9F4B57]',
  },
  'Hotel Dining': {
    bg: 'from-[#F3EFE8] to-[#E2D8C7]',
    icon: <Hotel className="w-8 h-8" />,
    accent: 'text-[#6D5B3E]',
  },
  'Fine Dining': {
    bg: 'from-[#EFECE8] to-[#DBD5CC]',
    icon: <Sparkles className="w-8 h-8" />,
    accent: 'text-[#5A4F42]',
  },
  'Street Food': {
    bg: 'from-[#FFF3E3] to-[#F5E0C3]',
    icon: <Store className="w-8 h-8" />,
    accent: 'text-[#B5651D]',
  },
};

export const VenueImage: React.FC<VenueImageProps> = ({
  imageUrl,
  name,
  category,
  className = 'h-44 w-full',
  compact = false,
}) => {
  if (imageUrl) {
    return (
      <div className={`relative overflow-hidden bg-cream ${className}`}>
        <img
          src={resolveMediaUrl(imageUrl) || imageUrl}
          alt={name}
          loading="lazy"
          className="h-full w-full object-cover transition-transform duration-500 group-hover:scale-105"
        />
      </div>
    );
  }

  const theme = CATEGORY_THEME[category] || {
    bg: 'from-[#F8F3EC] to-[#EDE4D8]',
    icon: <Utensils className="w-8 h-8" />,
    accent: 'text-[#7C6652]',
  };

  return (
    <div
      className={`relative overflow-hidden bg-gradient-to-br ${theme.bg} flex flex-col items-center justify-center text-center px-4 ${className}`}
    >
      <div className={`rounded-2xl bg-white/70 p-3 shadow-sm ${theme.accent}`}>
        {theme.icon}
      </div>
      {!compact && (
        <div className="mt-2.5 flex flex-col items-center">
          <span className="text-[11px] font-semibold uppercase tracking-wider text-charcoal/55">
            {category}
          </span>
          <span className="mt-0.5 text-[10px] text-muted/80">
            No verified venue photo yet
          </span>
        </div>
      )}
    </div>
  );
};
