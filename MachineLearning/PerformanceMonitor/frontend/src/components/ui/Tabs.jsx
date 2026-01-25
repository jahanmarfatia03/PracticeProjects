import React from 'react';
import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

export function Tabs({ defaultValue, value, onValueChange, children, className }) {
    const [selected, setSelected] = React.useState(defaultValue || value);

    React.useEffect(() => {
        if (value !== undefined) setSelected(value);
    }, [value]);

    const handleSelect = (val) => {
        setSelected(val);
        if (onValueChange) onValueChange(val);
    };

    return (
        <div className={twMerge("w-full", className)} data-selected={selected}>
            {React.Children.map(children, (child) => {
                if (React.isValidElement(child)) {
                    return React.cloneElement(child, { selectedValue: selected, onSelect: handleSelect });
                }
                return child;
            })}
        </div>
    );
}

export function TabsList({ children, className, selectedValue, onSelect }) {
    return (
        <div className={twMerge("inline-flex h-10 items-center justify-center rounded-md bg-slate-900 p-1 text-slate-400", className)}>
            {React.Children.map(children, (child) => {
                if (React.isValidElement(child)) {
                    return React.cloneElement(child, { selectedValue, onSelect });
                }
                return child;
            })}
        </div>
    );
}

export function TabsTrigger({ value, children, className, selectedValue, onSelect }) {
    const isSelected = selectedValue === value;
    return (
        <button
            className={twMerge(
                "inline-flex items-center justify-center whitespace-nowrap rounded-sm px-3 py-1.5 text-sm font-medium ring-offset-background transition-all focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50",
                isSelected ? "bg-cyan-950 text-cyan-400 shadow-sm" : "hover:bg-slate-800 hover:text-slate-100",
                className
            )}
            onClick={() => onSelect(value)}
        >
            {children}
        </button>
    );
}

export function TabsContent({ value, children, className, selectedValue }) {
    if (value !== selectedValue) return null;
    return (
        <div className={twMerge("mt-2 ring-offset-background focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2", className)}>
            {children}
        </div>
    );
}
