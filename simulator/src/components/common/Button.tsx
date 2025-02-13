import React from "react";

interface ButtonProps
  extends React.DetailedHTMLProps<
    React.HTMLAttributes<HTMLDivElement>,
    HTMLDivElement
  > {
  children: React.ReactNode;
  className?: string;
}

export const Button = (props: ButtonProps) => {
  const { children, className, ...divProps } = props;
  return (
    <div
      className={
        "w-max flex items-center gap-2 px-2 py-1 bg-primary rounded font-bold text-accent text-[14px] shadow-lg hover:text-secondary cursor-pointer " +
        className
      }
      {...divProps}
    >
      {children}
    </div>
  );
};
