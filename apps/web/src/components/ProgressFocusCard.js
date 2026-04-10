import { jsx as _jsx, jsxs as _jsxs, Fragment as _Fragment } from "react/jsx-runtime";
export function ProgressFocusCard({ mastery }) {
    const sorted = Object.entries(mastery).sort((a, b) => a[1] - b[1]);
    const weakest = sorted.slice(0, 3);
    const weakestTotal = weakest.reduce((sum, [, score]) => sum + score, 0);
    return (_jsxs("section", { className: "card", children: [_jsx("h2", { children: "Learning Focus" }), sorted.length === 0 ? (_jsx("p", { children: "No interactions yet. Start chatting or run SQL to build your profile." })) : (_jsxs(_Fragment, { children: [_jsx("p", { children: "Weakest concepts first:" }), _jsx("ul", { children: weakest.map(([concept, score]) => {
                            const normalized = weakestTotal > 0 ? (score / weakestTotal) * 100 : 0;
                            return _jsxs("li", { children: [concept, ": ", Math.round(normalized), "%"] }, concept);
                        }) })] }))] }));
}
