import React, { useEffect, useMemo, useState } from "react";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000/api";
const money = (value) => new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR" }).format(Number(value));

export default function App() {
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("");
  const [token, setToken] = useState(localStorage.getItem("shopzone_token") || "");
  const [username, setUsername] = useState(localStorage.getItem("shopzone_user") || "");
  const [cart, setCart] = useState([]);
  const [orders, setOrders] = useState([]);
  const [notice, setNotice] = useState("");
  const [authMode, setAuthMode] = useState("login");
  const [auth, setAuth] = useState({ username: "", email: "", password: "" });
  const [address, setAddress] = useState("");
  const [busy, setBusy] = useState(false);

  const headers = useMemo(() => token ? { "Content-Type": "application/json", Authorization: `Token ${token}` } : { "Content-Type": "application/json" }, [token]);

  async function request(path, options = {}) {
    const response = await fetch(`${API}${path}`, { ...options, headers: { ...headers, ...(options.headers || {}) } });
    const data = response.status === 204 ? null : await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data?.detail || `Request failed (${response.status})`);
    return data;
  }
  async function loadCatalog() {
    try {
      const query = new URLSearchParams();
      if (search) query.set("search", search);
      if (category) query.set("category", category);
      const [p, c] = await Promise.all([fetch(`${API}/products/?${query}`).then(r => r.json()), fetch(`${API}/categories/`).then(r => r.json())]);
      setProducts(p.results || p); setCategories(c.results || c);
    } catch { setNotice("Cannot reach the API. Check that the backend is running."); }
  }
  async function loadAccount() {
    if (!token) return;
    try {
      const [c, o] = await Promise.all([request("/cart/"), request("/orders/")]);
      setCart(c); setOrders(o);
    } catch { logout(); }
  }
  useEffect(() => { loadCatalog(); }, [search, category]);
  useEffect(() => { loadAccount(); }, [token]);

  function logout() {
    setToken(""); setUsername(""); setCart([]); setOrders([]);
    localStorage.removeItem("shopzone_token"); localStorage.removeItem("shopzone_user");
  }
  async function authenticate(e) {
    e.preventDefault(); setBusy(true); setNotice("");
    try {
      const endpoint = authMode === "login" ? "/login/" : "/register/";
      const body = authMode === "login" ? { username: auth.username, password: auth.password } : auth;
      const data = await request(endpoint, { method: "POST", body: JSON.stringify(body) });
      setToken(data.token); setUsername(data.username);
      localStorage.setItem("shopzone_token", data.token); localStorage.setItem("shopzone_user", data.username);
      setNotice(`Welcome, ${data.username}!`);
    } catch (err) { setNotice(err.message); }
    finally { setBusy(false); }
  }
  async function addToCart(product) {
    if (!token) { setNotice("Please log in before adding items to your cart."); return; }
    try {
      await request("/cart/items/", { method: "POST", body: JSON.stringify({ product_id: product.id, quantity: 1 }) });
      await loadAccount(); setNotice(`${product.name} added to your cart.`);
    } catch (err) { setNotice(err.message); }
  }
  async function removeItem(id) {
    try { await request(`/cart/items/${id}/`, { method: "DELETE" }); await loadAccount(); }
    catch (err) { setNotice(err.message); }
  }
  async function checkout() {
    setBusy(true);
    try {
      const order = await request("/checkout/", { method: "POST", body: JSON.stringify({ shipping_address: address, payment_method: "demo" }) });
      setNotice(`Order #${order.id} placed. Demo payment status: ${order.payment_status}.`);
      setAddress(""); await loadAccount(); await loadCatalog();
    } catch (err) { setNotice(err.message); }
    finally { setBusy(false); }
  }
  const total = cart.reduce((sum, item) => sum + Number(item.line_total), 0);

  return <div className="app">
    <header className="topbar"><a className="brand" href="#">shop<span>zone</span></a><div className="search"><input value={search} onChange={e => setSearch(e.target.value)} placeholder="Search products..." /><select value={category} onChange={e => setCategory(e.target.value)}><option value="">All categories</option>{categories.map(c => <option key={c.id} value={c.slug}>{c.name}</option>)}</select></div><div className="account">{token ? <><span>Hi, {username}</span><button className="secondary" onClick={logout}>Log out</button></> : <span>Customer store</span>}</div></header>
    <main>
      <section className="hero"><div><p className="eyebrow">THE EVERYDAY MARKETPLACE</p><h1>Good finds.<br/><em>Better everyday.</em></h1><p>Discover useful products across electronics, fashion and home.</p><a href="#catalog" className="cta">Explore products ↓</a></div><div className="hero-art"><div className="orb">S</div><span className="float-card">SHOP SMART<br/><b>Live better.</b></span></div></section>
      {notice && <div className="notice" role="status">{notice}<button onClick={() => setNotice("")}>×</button></div>}
      <section className="layout">
        <div className="catalog" id="catalog"><div className="section-head"><div><p className="eyebrow">CURATED FOR YOU</p><h2>Shop products</h2></div><span>{products.length} items</span></div>
          <div className="products">{products.map((p, i) => <article className="product" key={p.id}><div className={`product-art art-${i % 6}`}>{p.image_url ? <img src={p.image_url} alt={p.name}/> : <span>{p.category_name?.slice(0,1) || "S"}</span>}</div><div className="product-info"><small>{p.category_name}</small><h3>{p.name}</h3><p>{p.description}</p><div className="product-bottom"><b>{money(p.price)}</b><button onClick={() => addToCart(p)} disabled={!p.stock}>{p.stock ? "Add +" : "Sold out"}</button></div><small>{p.stock} in stock</small></div></article>)}</div>
          {!products.length && <div className="empty">No products found. Try another search.</div>}
        </div>
        <aside className="sidebar">
          {!token ? <div className="panel"><p className="eyebrow">YOUR ACCOUNT</p><h2>{authMode === "login" ? "Welcome back" : "Create account"}</h2><form onSubmit={authenticate}><input required placeholder="Username" value={auth.username} onChange={e => setAuth({...auth, username:e.target.value})}/>{authMode === "register" && <input required type="email" placeholder="Email" value={auth.email} onChange={e => setAuth({...auth, email:e.target.value})}/>}<input required type="password" minLength="8" placeholder="Password" value={auth.password} onChange={e => setAuth({...auth, password:e.target.value})}/><button className="wide" disabled={busy}>{busy ? "Please wait..." : authMode === "login" ? "Sign in" : "Register"}</button></form><button className="link" onClick={() => setAuthMode(authMode === "login" ? "register" : "login")}>{authMode === "login" ? "New here? Create an account" : "Already registered? Sign in"}</button></div> : <>
            <div className="panel"><p className="eyebrow">YOUR BAG</p><h2>Shopping cart <span className="count">{cart.length}</span></h2>{cart.map(item => <div className="cart-row" key={item.id}><div><b>{item.product.name}</b><small>{item.quantity} × {money(item.product.price)}</small></div><button className="remove" onClick={() => removeItem(item.id)}>Remove</button></div>)}{!cart.length && <p className="muted">Your cart is empty.</p>}<div className="total"><span>Subtotal</span><b>{money(total)}</b></div><textarea value={address} onChange={e => setAddress(e.target.value)} placeholder="Shipping address (required for checkout)" rows="3"/><button className="wide" disabled={!cart.length || busy} onClick={checkout}>Checkout · Demo payment</button><small className="muted">Demo only: no real payment is processed.</small></div>
            <div className="panel"><p className="eyebrow">ORDER HISTORY</p><h2>Your orders</h2>{orders.slice(0,4).map(o => <div className="order-row" key={o.id}><b>Order #{o.id}</b><span>{o.status} · {money(o.total)}</span></div>)}{!orders.length && <p className="muted">Your orders will appear here.</p>}</div>
          </>}
          <div className="admin-hint">Store administration is available at <a href="http://localhost:8000/admin/" target="_blank" rel="noreferrer">Django Admin ↗</a></div>
        </aside>
      </section>
    </main>
    <footer>SHOPZONE <span>Built as an end-to-end DevOps learning project.</span></footer>
  </div>;
}
