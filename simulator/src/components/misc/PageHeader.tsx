import React from "react";
import { TypeAnimation } from "react-type-animation";

export const PageHeader = () => {
  return (
    <div className="flex flex-col items-center justify-center">
      {/* Logo
      <img src="/logo.png" alt="logo" /> */}

      {/* Title */}
      <div className="font-rationale font-bold text-[42px] text-center">
        <div>[SC2079]</div>
        <div>Multi-Disciplinary Design Project</div>
      </div>

      {/* Subtitle */}
      <TypeAnimation
        sequence={[
          "A robotic car system",
          1000, // wait 1s
        ]}
        wrapper="div"
        cursor={true}
        repeat={Infinity}
        className="text-[24px] text-accent text-center"
      />
    </div>
  );
};
