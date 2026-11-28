import { Reconciliation, Payments } from "./Panels";
import { WebhookDeliveries } from "./WebhookDeliveries";
import { Payouts } from "./Payouts";
import { Ledger } from "./Ledger";
import { Wallets } from "./Wallets";
import { Transfers } from "./Transfers";
import { Component, useEffect, useState, type ReactNode } from "react";
import { api } from "./api";
import { Session } from "./ui";
import "./style.css";
const pages = [
    "Wallets",
    "Transfers",
    "Ledger",
    "Reconciliation",
    "Payments",
    "Payouts",
    "Webhooks",
];
function currentPage() {
    const hash = location.hash.slice(1);
    return pages.includes(hash) ? hash : "Wallets";
}
class Boundary extends Component<{ children: ReactNode }, { failed: boolean }> {
    state = { failed: false };
    static getDerivedStateFromError() {
        return { failed: true };
    }
    render() {
        return this.state.failed ? (
            <section role="alert">
                This page could not be displayed. Reload to try again.
            </section>
        ) : (
            this.props.children
        );
    }
}
export default function App() {
    const [page, setPage] = useState(currentPage);
    const [keys, setKeys] = useState({ admin: "", merchant: "" });
    const [offline, setOffline] = useState(false);
    const [dark, setDark] = useState(false);
    useEffect(() => {
        const change = () => setPage(currentPage());
        addEventListener("hashchange", change);
        let active = true;
        void api("/health", { admin: "", merchant: "" })
            .then(() => {
                if (active) setOffline(false);
            })
            .catch(() => {
                if (active) setOffline(true);
            });
        return () => {
            active = false;
            removeEventListener("hashchange", change);
        };
    }, []);
    return (
        <Session.Provider value={{ keys, offline: setOffline }}>
            <div className={dark ? "layout dark" : "layout"}>
                <a
                    className="skip"
                    href="#main"
                    onClick={(event) => {
                        event.preventDefault();
                        document.getElementById("main")?.focus();
                    }}
                >
                    Skip to content
                </a>
                <aside>
                    <a className="brand" href="#Wallets">
                        <span className="mark">bc</span>Bhole Chature
                    </a>
                    <p className="eyebrow">FINANCIAL LEDGER</p>
                    <nav aria-label="Dashboard">
                        {pages.map((name) => (
                            <a
                                key={name}
                                href={"#" + name}
                                aria-current={
                                    page === name ? "page" : undefined
                                }
                            >
                                {name}
                            </a>
                        ))}
                    </nav>
                    <div className="aside-footer">
                        <span>Local simulation</span>
                        <button onClick={() => setDark(!dark)}>
                            {dark ? "Light" : "Dark"} theme
                        </button>
                    </div>
                </aside>
                <div className="workspace">
                    <header>
                        <span>
                            Merchant workspace <b>/ {page}</b>
                        </span>
                        <details>
                            <summary>Credentials</summary>
                            <label>
                                Admin key
                                <input
                                    type="password"
                                    autoComplete="off"
                                    value={keys.admin}
                                    onChange={(e) =>
                                        setKeys({
                                            ...keys,
                                            admin: e.target.value,
                                        })
                                    }
                                />
                            </label>
                            <label>
                                Merchant API key
                                <input
                                    type="password"
                                    autoComplete="off"
                                    value={keys.merchant}
                                    onChange={(e) =>
                                        setKeys({
                                            ...keys,
                                            merchant: e.target.value,
                                        })
                                    }
                                />
                            </label>
                            <small>Memory only · cleared on reload</small>
                            <button
                                onClick={() =>
                                    setKeys({ admin: "", merchant: "" })
                                }
                            >
                                Clear keys
                            </button>
                        </details>
                    </header>
                    <main id="main" tabIndex={-1}>
                        <div className="page-heading">
                            <div>
                                <p className="eyebrow">THE MERCHANT CONSOLE</p>
                                <h1>{page}</h1>
                                <p>Every movement accounted for.</p>
                            </div>
                            <span className="tag">
                                INR / USD · integer minor units
                            </span>
                        </div>
                        {offline && (
                            <p role="alert" className="error">
                                Backend unreachable. Start the API server and
                                try again.
                            </p>
                        )}
                        <Boundary>
                            <div className="page-content">
                                {page === "Wallets" ? (
                                    <Wallets />
                                ) : page === "Transfers" ? (
                                    <Transfers />
                                ) : page === "Ledger" ? (
                                    <Ledger />
                                ) : page === "Reconciliation" ? (
                                    <Reconciliation />
                                ) : page === "Payments" ? (
                                    <Payments />
                                ) : page === "Payouts" ? (
                                    <Payouts />
                                ) : (
                                    <WebhookDeliveries />
                                )}
                            </div>
                        </Boundary>
                        <footer>
                            Team Bhole Chature · Append-only history · UTC
                            timestamps
                        </footer>
                    </main>
                </div>
            </div>
        </Session.Provider>
    );
}
