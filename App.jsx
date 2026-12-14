import React, { useState } from "react";
import axios from "axios";
import "./App.css";

function App() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);

  const handleSearch = async () => {
    
    if (!query) return;
    setLoading(true);
    try {
      const response = await axios.post("http://localhost:5000/search", { query });
      console.log("Products fetched:", response.data); // 🐞 Debug log
      setResults(response.data);
    } catch (error) {
      console.error("Search failed:", error);
      alert("An error occurred while searching.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="App">
      <h1>🛒 Product Comparison with Sentiment Analysis</h1>

      <div className="search-bar">
        <input
          type="text"
          placeholder="Enter product name (e.g. airdopes, smartphone)..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <button onClick={handleSearch} disabled={loading}>
          {loading ? "Searching..." : "Search"}
        </button>
      </div>

      <div className="results-container">
        {results.length === 0 && !loading && (
          <p className="no-results">No products found. Try another search.</p>
        )}

        {results.map((product, index) => (
          <div key={index} className="product-card">
            <img
              src={product.image || "https://via.placeholder.com/150"}
              alt={product.name}
              onError={(e) => { e.target.src = "https://via.placeholder.com/150"; }}
            />
            <h3>{product.name}</h3>
            <p><strong>Price:</strong> ₹{product.price}</p>
            <p><strong>Website:</strong> {product.site}</p>
            <p><strong>Verdict:</strong> {product.verdict}</p>

            {product.stats && (
              <div className="sentiment-stats">
                <p><strong>Sentiment Summary:</strong></p>
                <ul>
                  <li>Positive: {product.stats.positive}%</li>
                  <li>Neutral: {product.stats.neutral}%</li>
                  <li>Negative: {product.stats.negative}%</li>
                </ul>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

export default App;
