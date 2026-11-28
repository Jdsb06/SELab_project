import { render, screen, fireEvent } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import App from "./App";
test("accessible shell and memory credentials", () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response("{}")));
    render(<App />);
    expect(screen.getByRole("navigation")).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText("Admin key"), {
        target: { value: "temporary" },
    });
    fireEvent.click(screen.getByText("Clear keys"));
    expect(screen.getByLabelText("Admin key")).toHaveValue("");
    fireEvent.click(screen.getByText("Dark theme"));
    expect(screen.getByText("Light theme")).toBeInTheDocument();
});
test("wallet route renders the actual operation", () => {
    render(<App />);
    expect(screen.getByText("Open a wallet")).toBeInTheDocument();
});
