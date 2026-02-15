import React from "react";
import "./Header.css";

export default function Header() {
  return (
    <header className="app-header">
      <div className="logo-box">
        <img src="/leaf.png" alt="AgroPredict Logo" />
        <span>AgroPredict</span>
      </div>
    </header>
  );
}
