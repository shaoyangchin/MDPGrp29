import React from "react";
import { TypeAnimation } from "react-type-animation";

export const PageHeader = () => {
  return (
    <div className="flex flex-col items-center justify-center">
      {/* Logo
      <img src="/logo.png" alt="logo" /> */}

      {/* Title */}
      <div className="font-mono font-bold text-[42px] text-center">
        <div>[SC2079]</div>
        <div>Multi-Disciplinary Design Project</div>
      </div>

      {/* Subtitle */}
      <div className="font-mono text-center text-[18px] mt-2">
        [Group 29 - Simulator]
      </div>
    </div>
  );
};
