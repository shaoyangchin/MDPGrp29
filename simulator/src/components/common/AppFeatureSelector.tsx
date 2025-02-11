import React, { useState } from "react";
import { FaChevronDown, FaSitemap, FaEye, FaBrain } from "react-icons/fa";

interface AppFeatureSelectorProps {
  selectedFeature: AppFeaturesEnum;
  setSelectedFeature: React.Dispatch<React.SetStateAction<AppFeaturesEnum>>;
}

export const AppFeatureSelector = (props: AppFeatureSelectorProps) => {
  const { selectedFeature, setSelectedFeature } = props;

  const [isOpen, setIsOpen] = useState(false);

  return (
    <div className="relative mt-4 flex justify-center">
      <div className="relative min-w-[210px] bg-primary text-accent px-2 py-1 rounded shadow-xl">
        {/* Selector */}
        <div
          className="flex items-center justify-between cursor-pointer gap-2"
          onClick={() => setIsOpen((prev) => !prev)}
        >
          {AppFeaturesLogoMap[selectedFeature]}
          <span className="font-bold">{selectedFeature}</span>
          <FaChevronDown
            className={`w-[12px] h-[12px] ${
              isOpen && "rotate-180"
            } transition-all`}
          />
        </div>

        {/* Options */}
        {isOpen && (
          <div className="absolute top-full left-0 w-full bg-primary text-accent mt-1 rounded shadow-lg">
            {Object.values(AppFeaturesEnum).map((feature) => (
              <div
                key={feature}
                className="flex items-center gap-2 px-2 py-1 cursor-pointer hover:bg-secondary"
                onClick={() => {
                  setSelectedFeature(feature);
                  setIsOpen(false);
                }}
              >
                {AppFeaturesLogoMap[feature]}
                <span>{feature}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

// Helpers
export enum AppFeaturesEnum {
  Algorithm = "Algorithm",
  // Symbol_Recognition = "Symbol Recognition",
  // Rasberry_Pi = "Rasberry Pi",
}
const AppFeaturesLogoMap = {
  [AppFeaturesEnum.Algorithm]: <FaSitemap />,
  // [AppFeaturesEnum.Symbol_Recognition]: <FaEye />,
  // [AppFeaturesEnum.Rasberry_Pi]: <FaBrain />,
};
