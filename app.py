import sqlite3
import time
from flask import Flask, render_template_string, request, redirect, session, g, abort

app = Flask(__name__)
app.secret_key = "quickbite-secret-key"
DATABASE = "quickbite.db"
CHECKOUT_EXPIRY_SECONDS = 300

CATEGORIES = ["All", "Pizza", "Burger", "Biryani", "Chinese", "Healthy", "Dessert"]

TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>QuickBite - Food Delivery</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; font-family: Arial, sans-serif; }
        body {
            background: linear-gradient(180deg, #020617 0%, #0f172a 100%);
            color: #f8fafc;
        }
        a { text-decoration: none; }
        .navbar {
            background: rgba(2, 6, 23, 0.95);
            padding: 16px 24px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 2px 20px rgba(0,0,0,0.25);
            position: sticky;
            top: 0;
            z-index: 10;
            flex-wrap: wrap;
            gap: 12px;
            border-bottom: 1px solid #1e293b;
        }
        .logo { font-size: 28px; font-weight: bold; color: #f97316; }
        .nav-right { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
        .btn {
            background: linear-gradient(135deg, #f97316, #ea580c);
            color: white;
            padding: 10px 16px;
            border: none;
            border-radius: 12px;
            cursor: pointer;
            display: inline-block;
            font-weight: 600;
        }
        .btn:hover { opacity: 0.95; transform: translateY(-1px); }
        .btn-light {
            background: #1e293b;
            color: #f8fafc;
            border: 1px solid #334155;
        }
        .btn-danger { background: #dc2626; color: white; }
        .small-btn {
            background: #1e293b;
            color: #f8fafc;
            border: 1px solid #334155;
            border-radius: 10px;
            padding: 8px 12px;
            cursor: pointer;
        }

        .hero {
            padding: 36px 20px 14px;
            background: radial-gradient(circle at top left, rgba(249,115,22,0.18) 0%, rgba(15,23,42,0.95) 40%, #020617 100%);
        }
        .hero-shell {
            max-width: 1200px;
            margin: 0 auto;
            display: grid;
            grid-template-columns: 1.05fr 0.95fr;
            gap: 22px;
            align-items: center;
        }
        .hero-card {
            background: rgba(15, 23, 42, 0.78);
            backdrop-filter: blur(10px);
            border: 1px solid #334155;
            border-radius: 28px;
            padding: 28px;
            box-shadow: 0 18px 40px rgba(0, 0, 0, 0.28);
        }
        .hero h1 {
            font-size: 54px;
            max-width: 760px;
            line-height: 1.02;
            letter-spacing: -1.4px;
            color: #ffffff;
        }
        .hero p {
            margin-top: 16px;
            font-size: 17px;
            color: #cbd5e1;
            max-width: 650px;
            line-height: 1.7;
        }
        .hero-badges {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            margin-top: 18px;
        }
        .hero-chip {
            background: rgba(255,255,255,0.06);
            border: 1px solid #334155;
            color: #f8fafc;
            padding: 10px 14px;
            border-radius: 999px;
            font-size: 13px;
            font-weight: 600;
        }
        .hero-showcase { display: grid; gap: 14px; }
        .showcase-main {
            min-height: 390px;
            border-radius: 28px;
            overflow: hidden;
            position: relative;
            box-shadow: 0 18px 36px rgba(0, 0, 0, 0.32);
        }
        .showcase-main img { width: 100%; height: 100%; object-fit: cover; display: block; }
        .showcase-overlay {
            position: absolute;
            inset: auto 16px 16px 16px;
            background: rgba(2, 6, 23, 0.86);
            backdrop-filter: blur(8px);
            border-radius: 22px;
            padding: 18px;
            border: 1px solid #334155;
        }
        .mini-cards { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }
        .mini-card {
            background: #0f172a;
            border: 1px solid #1e293b;
            border-radius: 20px;
            padding: 16px;
            box-shadow: 0 10px 24px rgba(0, 0, 0, 0.22);
        }
        .mini-card h4 { font-size: 15px; margin-bottom: 6px; color: #ffffff; }
        .mini-card p { font-size: 13px; color: #94a3b8; line-height: 1.5; }

        .search-bar { margin-top: 22px; display: flex; gap: 12px; flex-wrap: wrap; }
        .search-bar input,
        .search-bar select,
        .auth-card input,
        .admin-form input,
        .admin-form select,
        .checkout-form textarea,
        .checkout-form select,
        .checkout-form input {
            padding: 12px 14px;
            border: 1px solid #334155;
            border-radius: 12px;
            min-width: 220px;
            width: 100%;
            background: #020617;
            color: #f8fafc;
        }

        .section { padding: 18px 20px; }
        .section-inner { max-width: 1200px; margin: 0 auto; }
        .section-title { font-size: 30px; margin-bottom: 16px; color: #ffffff; }
        .offers { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-top: 10px; }
        .offer-card {
            background: linear-gradient(135deg, #0f172a, #111827);
            color: white;
            border-radius: 24px;
            padding: 24px;
            position: relative;
            overflow: hidden;
            border: 1px solid #1e293b;
        }
        .offer-card::after {
            content: '';
            position: absolute;
            width: 120px;
            height: 120px;
            border-radius: 50%;
            background: rgba(249,115,22,0.08);
            right: -20px;
            top: -20px;
        }

        .section-head {
            display: flex;
            justify-content: space-between;
            align-items: end;
            gap: 16px;
            margin-bottom: 18px;
            flex-wrap: wrap;
        }
        .section-kicker {
            color: #f97316;
            font-weight: 700;
            font-size: 14px;
            letter-spacing: 0.3px;
        }

        .category-strip {
            display: flex;
            gap: 12px;
            overflow-x: auto;
            padding-bottom: 8px;
            margin-top: 8px;
            margin-bottom: 18px;
        }
        .category-pill {
            background: #0f172a;
            border: 1px solid #334155;
            border-radius: 999px;
            padding: 12px 16px;
            font-weight: 600;
            color: #e2e8f0;
            white-space: nowrap;
        }

        .container {
            width: 100%;
            display: block;
        }

        .products {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(270px, 1fr));
            gap: 22px;
        }
        .card {
            background: linear-gradient(180deg, #0f172a 0%, #020617 100%);
            border-radius: 24px;
            overflow: hidden;
            box-shadow: 0 14px 30px rgba(0,0,0,0.25);
            border: 1px solid #1e293b;
            transition: transform 0.25s ease, box-shadow 0.25s ease;
        }
        .card:hover {
            transform: translateY(-6px);
            box-shadow: 0 20px 38px rgba(0,0,0,0.35);
        }
        .card img { width: 100%; height: 220px; object-fit: cover; }
        .card-content { padding: 20px; }
        .price { font-weight: bold; font-size: 20px; color: #f97316; }
        .meta {
            display: flex;
            justify-content: space-between;
            color: #cbd5e1;
            font-size: 14px;
            margin: 10px 0 16px;
        }

        .cart,
        .profile-card,
        .admin-card,
        .cart-list-card,
        .checkout-card,
        .auth-card {
            background: linear-gradient(180deg, #0f172a 0%, #020617 100%);
            border-radius: 24px;
            box-shadow: 0 12px 30px rgba(0,0,0,0.22);
            padding: 28px;
            border: 1px solid #1e293b;
            color: #f8fafc;
        }

        .cart { position: sticky; top: 92px; }
        .cart h3 { margin-bottom: 16px; font-size: 28px; }
        .cart-item { background: #111827; padding: 14px; border-radius: 16px; margin-bottom: 12px; }
        .cart-line { display: flex; justify-content: space-between; margin: 8px 0; color: #cbd5e1; }
        .cart-total { font-weight: bold; font-size: 18px; color: #ffffff; }
        .tag {
            background: rgba(249,115,22,0.14);
            color: #fdba74;
            display: inline-block;
            padding: 6px 12px;
            border-radius: 999px;
            font-size: 12px;
            margin-bottom: 10px;
            border: 1px solid rgba(249,115,22,0.25);
        }

        .footer {
            background: #020617;
            padding: 24px;
            text-align: center;
            color: #94a3b8;
            margin-top: 26px;
            border-top: 1px solid #1e293b;
        }

        .auth-wrap {
            min-height: calc(100vh - 80px);
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 30px;
        }

        .alert {
            margin-bottom: 16px;
            padding: 12px 14px;
            border-radius: 12px;
            background: #7f1d1d;
            color: #fecaca;
        }
        .success { background: #14532d; color: #bbf7d0; }

        .profile-wrap, .admin-wrap, .checkout-wrap {
            max-width: 1100px;
            margin: 32px auto;
            padding: 0 20px;
        }

        .profile-hero {
            background: linear-gradient(135deg, rgba(249,115,22,0.16), #0f172a, #111827);
            border-radius: 24px;
            padding: 28px;
            display: flex;
            justify-content: space-between;
            gap: 20px;
            align-items: center;
            margin-bottom: 22px;
            border: 1px solid #334155;
        }
        .profile-avatar {
            width: 84px;
            height: 84px;
            border-radius: 50%;
            background: linear-gradient(135deg, #f97316, #ea580c);
            color: white;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 30px;
            font-weight: bold;
        }
        .profile-stats {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 16px;
            margin-top: 18px;
        }
        .stat-box {
            background: #0f172a;
            border: 1px solid #1e293b;
            border-radius: 18px;
            padding: 16px;
            box-shadow: 0 8px 18px rgba(0,0,0,0.12);
        }
        .profile-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-top: 20px;
        }
        .info-box {
            background: #111827;
            border-radius: 18px;
            padding: 18px;
            border: 1px solid #1f2937;
        }

        .cart-page {
            max-width: 1100px;
            margin: 32px auto;
            padding: 0 20px;
            display: grid;
            grid-template-columns: 1fr 340px;
            gap: 24px;
        }
        .cart-page-item {
            display: flex;
            justify-content: space-between;
            gap: 16px;
            padding: 18px 0;
            border-bottom: 1px solid #1e293b;
        }
        .qty-actions { display: flex; gap: 10px; align-items: center; margin-top: 12px; flex-wrap: wrap; }

        .checkout-grid {
            display: grid;
            grid-template-columns: 1fr 360px;
            gap: 24px;
            align-items: start;
        }
        .checkout-form textarea { min-height: 100px; resize: vertical; }
        .payment-box {
            background: #111827;
            border-radius: 18px;
            padding: 16px;
            margin-top: 16px;
            border: 1px solid #1f2937;
        }

        .admin-grid {
            display: grid;
            grid-template-columns: 360px 1fr;
            gap: 24px;
            align-items: start;
        }
        .admin-form .form-group { margin-bottom: 12px; }
        .food-row {
            display: flex;
            justify-content: space-between;
            gap: 16px;
            align-items: center;
            padding: 14px 0;
            border-bottom: 1px solid #1e293b;
        }

        .product-detail-wrap {
            max-width: 1150px;
            margin: 32px auto;
            padding: 0 20px;
        }
        .product-detail-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 28px;
            align-items: start;
        }
        .product-image-box img {
            width: 100%;
            height: 430px;
            object-fit: cover;
            border-radius: 22px;
            display: block;
        }
        .product-title-row {
            display: flex;
            justify-content: space-between;
            gap: 18px;
            align-items: start;
            margin-bottom: 14px;
        }
        .product-price {
            font-size: 34px;
            font-weight: 700;
            color: #f97316;
            white-space: nowrap;
        }
        .product-meta-grid {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 12px;
            margin: 18px 0;
        }
        .product-meta-card {
            background: #111827;
            border: 1px solid #1f2937;
            border-radius: 16px;
            padding: 16px;
        }
        .product-description {
            color: #cbd5e1;
            line-height: 1.8;
            font-size: 16px;
        }
        .product-actions {
            display: flex;
            gap: 12px;
            flex-wrap: wrap;
            margin-top: 20px;
        }
        .card-clickable { cursor: pointer; }
        .card-link {
            color: inherit;
            display: block;
        }
        .description-box {
            width: 100%;
            min-height: 110px;
            padding: 12px 14px;
            border: 1px solid #334155;
            border-radius: 12px;
            background: #020617;
            color: #f8fafc;
            resize: vertical;
        }
        .admin-tabs { display:flex; gap:12px; flex-wrap:wrap; margin:16px 0 22px; }
        .table-wrap { overflow-x:auto; }
        table { width:100%; border-collapse: collapse; }
        th, td { padding: 12px 10px; border-bottom: 1px solid #1e293b; text-align:left; }
        th { color:#94a3b8; font-size: 13px; text-transform: uppercase; letter-spacing: 0.4px; }
        .empty-state { color:#94a3b8; padding:14px 0; }

        @media (max-width: 900px) {
            .cart-page, .admin-grid, .profile-grid, .checkout-grid, .profile-stats, .hero-shell, .offers, .product-detail-grid, .product-meta-grid {
                grid-template-columns: 1fr;
            }
            .hero h1 { font-size: 40px; }
            .cart { position: static; }
            .profile-hero { flex-direction: column; align-items: flex-start; }
            .mini-cards { grid-template-columns: 1fr; }
        }
    </style>
</head>
<body>
    <div class="navbar">
        <a href="/" class="logo">QuickBite</a>
        <div class="nav-right">
            {% if user %}
                {% if user.role == "admin" %}
                    <a class="btn btn-light" href="/admin">Admin Panel</a>
                {% endif %}
                <a class="btn btn-light" href="/profile">Profile</a>
                {% if user.role != "admin" %}<a class="btn btn-light" href="/cart">Cart ({{ cart_count }})</a>{% endif %}
                <span>Hi, {{ user.name }}</span>
            {% else %}
                <a class="btn btn-light" href="/login">Login</a>
                <a class="btn" href="/signup">Sign Up</a>
                <a class="btn btn-light" href="/cart">Cart ({{ cart_count }})</a>
            {% endif %}
            <a class="btn" href="/#menu">Browse Menu</a>
        </div>
    </div>

    {% if page == 'home' %}
        <section class="hero">
            <div class="hero-shell">
                <div class="hero-card">
                    <div class="tag">Fast delivery in your city</div>
                    <h1>Order Food Like a Pro 🚀<br>Fast, Fresh & Premium Experience</h1>
                    <p>Discover trending meals, top-rated restaurants, and a smoother shopping experience with a modern premium homepage design.</p>
                    {% if success %}<div class="alert success" style="margin:18px 0 0 0;">{{ success }}</div>{% endif %}
                    <div class="hero-badges">
                        <span class="hero-chip">30 min average delivery</span>
                        <span class="hero-chip">Freshly prepared meals</span>
                        <span class="hero-chip">Live cart & checkout flow</span>
                    </div>
                    <form method="GET" action="/" class="search-bar">
                        <input type="text" name="q" placeholder="Search pizza, burger, biryani..." value="{{ query }}">
                        <select name="category">
                            {% for cat in categories %}
                                <option value="{{ cat }}" {% if selected_category == cat %}selected{% endif %}>{{ cat }}</option>
                            {% endfor %}
                        </select>
                        <button class="btn" type="submit">Explore Menu</button>
                    </form>
                </div>
                <div class="hero-showcase">
                    <div class="showcase-main">
                        <img src="https://images.unsplash.com/photo-1504674900247-0877df9cc836?auto=format&fit=crop&w=1400&q=80" alt="Featured meal">
                        <div class="showcase-overlay">
                            <div class="tag" style="margin-bottom:8px;">Chef's Featured Combo</div>
                            <h3 style="font-size:24px; margin-bottom:6px;">Weekend Special Meal Box</h3>
                            <p style="color:#cbd5e1; line-height:1.6;">Loaded burger, fries, creamy pasta, dessert and cold drink in one value combo.</p>
                        </div>
                    </div>
                    <div class="mini-cards">
                        <div class="mini-card">
                            <h4>Top Rated</h4>
                            <p>Curated meals from the best-rated restaurants near you.</p>
                        </div>
                        <div class="mini-card">
                            <h4>Best Offers</h4>
                            <p>Smart deals and combos to help users order more for less.</p>
                        </div>
                        <div class="mini-card">
                            <h4>Easy Checkout</h4>
                            <p>Cleaner cart, faster checkout, and a better overall experience.</p>
                        </div>
                    </div>
                </div>
            </div>
        </section>

        <section class="section">
            <div class="section-inner">
                <div class="section-head">
                    <div>
                        <div class="section-kicker">Exclusive offers</div>
                        <h2 class="section-title">Why users will love this homepage</h2>
                    </div>
                    <p style="max-width:420px; color:#94a3b8; line-height:1.7;">A stronger first impression with polished hero content, premium cards, tighter spacing, and no extra blank area.</p>
                </div>
                <div class="offers">
                    <div class="offer-card"><h3>Free Delivery</h3><p style="margin-top:8px; color:#cbd5e1;">On orders above ₹499 with a cleaner checkout flow.</p></div>
                    <div class="offer-card"><h3>Trending Picks</h3><p style="margin-top:8px; color:#cbd5e1;">Showcase best-selling food items in a more visual way.</p></div>
                    <div class="offer-card"><h3>Premium Design</h3><p style="margin-top:8px; color:#cbd5e1;">Modern sections, better spacing, softer cards and improved layout.</p></div>
                </div>
            </div>
        </section>

        <section class="section" id="menu">
            <div class="section-inner">
                <div class="section-head">
                    <div>
                        <div class="section-kicker">Popular menu</div>
                        <h2 class="section-title">Choose your favorite food</h2>
                    </div>
                    <p style="max-width:420px; color:#94a3b8; line-height:1.7;">Browse a cleaner product grid with better readability and a modern card-based presentation.</p>
                </div>

                <div class="category-strip">
                    {% for cat in categories %}
                        <span class="category-pill">{{ cat }}</span>
                    {% endfor %}
                </div>

                <div class="container">
                    <div class="products">
                        {% for item in foods %}
                        <div class="card card-clickable" onclick="window.location.href='/product/{{ item.id }}'">
                            <img src="{{ item.image }}" alt="{{ item.name }}">
                            <div class="card-content">
                                <div style="display:flex; justify-content:space-between; gap:10px; align-items:start;">
                                    <div>
                                        <h3>{{ item.name }}</h3>
                                        <p style="color:#94a3b8; margin-top:6px;">{{ item.restaurant }}</p>
                                    </div>
                                    <div class="price">₹{{ item.price }}</div>
                                </div>
                                <div class="meta">
                                    <span>⭐ {{ item.rating }}</span>
                                    <span>🕒 {{ item.time }}</span>
                                </div>
                                <p style="color:#94a3b8; line-height:1.6; margin-bottom:14px;">{{ (item.description or 'Freshly prepared meal made with quality ingredients and rich flavor.')[:90] }}{% if item.description and item.description|length > 90 %}...{% endif %}</p>
                                <div style="display:flex; justify-content:space-between; align-items:center; margin-top:10px; gap:10px;">
                                    <span class="tag" style="margin-bottom:0;">{{ item.category }}</span>
                                    <div style="display:flex; gap:10px;" onclick="event.stopPropagation()">
                                        <a class="btn btn-light" href="/product/{{ item.id }}">View Details</a>
                                        <form method="POST" action="/add_to_cart/{{ item.id }}">
                                            <button class="btn" type="submit">Add to Cart</button>
                                        </form>
                                    </div>
                                </div>
                            </div>
                        </div>
                        {% endfor %}
                    </div>
                </div>
            </div>
        </section>

    {% elif page == 'product_detail' %}
        <div class="product-detail-wrap">
            <div class="product-detail-grid">
                <div class="profile-card product-image-box">
                    <img src="{{ item.image }}" alt="{{ item.name }}">
                </div>

                <div class="profile-card">
                    <div class="tag">{{ item.category }}</div>
                    <div class="product-title-row">
                        <div>
                            <h1 style="font-size:40px; margin-bottom:8px;">{{ item.name }}</h1>
                            <p style="color:#94a3b8; font-size:18px;">by {{ item.restaurant }}</p>
                        </div>
                        <div class="product-price">₹{{ item.price }}</div>
                    </div>

                    <div class="product-meta-grid">
                        <div class="product-meta-card">
                            <p style="color:#94a3b8; font-size:13px; margin-bottom:6px;">Rating</p>
                            <h3>⭐ {{ item.rating }}</h3>
                        </div>
                        <div class="product-meta-card">
                            <p style="color:#94a3b8; font-size:13px; margin-bottom:6px;">Delivery</p>
                            <h3>🕒 {{ item.time }}</h3>
                        </div>
                        <div class="product-meta-card">
                            <p style="color:#94a3b8; font-size:13px; margin-bottom:6px;">Category</p>
                            <h3>{{ item.category }}</h3>
                        </div>
                    </div>

                    <div class="info-box">
                        <h3 style="margin-bottom:12px;">Product Description</h3>
                        <p class="product-description">{{ item.description or 'Freshly prepared item made with quality ingredients and delicious taste. Perfect for a satisfying meal any time of the day.' }}</p>
                    </div>

                    <div class="product-actions">
                        {% if not user or user.role != "admin" %}
                        <form method="POST" action="/add_to_cart/{{ item.id }}">
                            <button class="btn" type="submit">Add to Cart</button>
                        </form>
                        <a class="btn btn-light" href="/cart">Go to Cart</a>
                        {% else %}
                        <a class="btn btn-light" href="/admin">Back to Admin</a>
                        <a class="btn btn-light" href="/admin/orders">View Orders</a>
                        {% endif %}
                        <a class="btn btn-light" href="/">Back to Home</a>
                    </div>
                </div>
            </div>
        </div>

    {% elif page == 'login' %}
        <div class="auth-wrap">
            <div class="auth-card">
                <h2>Login</h2>
                <p style="color:#94a3b8; margin-bottom:20px;">Access your QuickBite account.</p>
                {% if error %}<div class="alert">{{ error }}</div>{% endif %}
                {% if success %}<div class="alert success">{{ success }}</div>{% endif %}
                <form method="POST" action="/login">
                    <div class="form-group"><input type="email" name="email" placeholder="Email address" required></div><br>
                    <div class="form-group"><input type="password" name="password" placeholder="Password" required></div><br>
                    <button class="btn" type="submit" style="width:100%;">Login</button>
                </form>
                <p style="margin-top:16px; margin-bottom:6px;">User login: demo@quickbite.com / 123456</p>
                <p style="margin-bottom:0;">Admin login: admin@quickbite.com / admin123</p>
                <p style="margin-top:12px;">Don't have an account? <a href="/signup" style="color:#f97316;">Create one</a></p>
            </div>
        </div>

    {% elif page == 'signup' %}
        <div class="auth-wrap">
            <div class="auth-card">
                <h2>Create Account</h2>
                <p style="color:#94a3b8; margin-bottom:20px;">Sign up and start ordering.</p>
                {% if error %}<div class="alert">{{ error }}</div>{% endif %}
                <form method="POST" action="/signup">
                    <div class="form-group"><input type="text" name="name" placeholder="Full name" required></div><br>
                    <div class="form-group"><input type="email" name="email" placeholder="Email address" required></div><br>
                    <div class="form-group"><input type="password" name="password" placeholder="Password" required></div><br>
                    <button class="btn" type="submit" style="width:100%;">Create Account</button>
                </form>
                <p style="margin-top:12px;">Already have an account? <a href="/login" style="color:#f97316;">Login</a></p>
            </div>
        </div>

    {% elif page == 'profile' %}
        <div class="profile-wrap">
            <div class="profile-hero">
                <div style="display:flex; gap:18px; align-items:center;">
                    <div class="profile-avatar">{{ user.name[0] }}</div>
                    <div>
                        <div class="tag">User Dashboard</div>
                        <h2 style="font-size:34px;">Welcome back, {{ user.name }}</h2>
                        <p style="margin-top:8px; color:#cbd5e1;">Track your account, saved activity, and shopping details in one clean place.</p>
                    </div>
                </div>
                {% if user.role != "admin" %}<a class="btn" href="/cart">View Cart</a>{% else %}<a class="btn" href="/admin">Open Admin Panel</a>{% endif %}
            </div>

            <div class="profile-stats">
                <div class="stat-box">
                    <p style="color:#94a3b8; font-size:14px;">Cart Items</p>
                    <h3 style="font-size:28px; margin-top:6px;">{{ cart_count }}</h3>
                </div>
                <div class="stat-box">
                    <p style="color:#94a3b8; font-size:14px;">Account Role</p>
                    <h3 style="font-size:28px; margin-top:6px; text-transform:capitalize;">{{ user.role }}</h3>
                </div>
                <div class="stat-box">
                    <p style="color:#94a3b8; font-size:14px;">Order Status</p>
                    <h3 style="font-size:28px; margin-top:6px;">Active</h3>
                </div>
            </div>

            <div class="profile-grid">
                <div class="profile-card">
                    <div class="tag">Personal Info</div>
                    <h3 style="font-size:24px; margin-bottom:14px;">Your Details</h3>
                    <div class="info-box">
                        <p><strong>Name:</strong> {{ user.name }}</p>
                        <p style="margin-top:10px;"><strong>Email:</strong> {{ user.email }}</p>
                        <p style="margin-top:10px;"><strong>Role:</strong> {{ user.role }}</p>
                    </div>
                </div>
                <div class="profile-card">
                    <div class="tag">Quick Actions</div>
                    <h3 style="font-size:24px; margin-bottom:14px;">Manage Account</h3>
                    <div class="info-box">
                        <p style="margin-bottom:12px; color:#cbd5e1;">Jump quickly to the sections you need most.</p>
                        <div style="display:flex; gap:12px; flex-wrap:wrap;">
                            {% if user.role != 'admin' %}<a class="btn btn-light" href="/cart">Open Cart</a>
                            <a class="btn btn-light" href="/checkout">Checkout</a>{% endif %}
                            <a class="btn btn-danger" href="/logout">Logout</a>
                            {% if user.role == 'admin' %}
                                <a class="btn btn-light" href="/admin">Admin Panel</a>
                                <a class="btn btn-light" href="/admin/orders">Orders</a>
                            {% endif %}
                        </div>
                    </div>
                </div>
            </div>
        </div>

    {% elif page == 'cart' %}
        <div class="cart-page">
            <div class="cart-list-card">
                <div class="tag">Your Order</div>
                <h2 style="font-size:34px; margin-bottom:8px;">Shopping Cart</h2>
                <p style="color:#94a3b8; margin-bottom:20px;">Review your selected items before checkout.</p>
                {% if cart_items %}
                    {% for item in cart_items %}
                    <div class="cart-page-item">
                        <div>
                            <h3>{{ item.name }}</h3>
                            <p style="color:#94a3b8; margin-top:6px;">{{ item.restaurant }}</p>
                            <p style="margin-top:8px;"><strong>Price:</strong> ₹{{ item.price }}</p>
                            <div class="qty-actions">
                                <form method="POST" action="/update_cart/{{ item.id }}/decrease"><button class="small-btn" type="submit">-</button></form>
                                <span><strong>{{ item.qty }}</strong></span>
                                <form method="POST" action="/update_cart/{{ item.id }}/increase"><button class="small-btn" type="submit">+</button></form>
                                <form method="POST" action="/remove_from_cart/{{ item.id }}"><button class="small-btn" type="submit">Remove</button></form>
                            </div>
                        </div>
                        <div><strong>₹{{ item.line_total }}</strong></div>
                    </div>
                    {% endfor %}
                {% else %}
                    <p style="color:#94a3b8;">Your cart is empty.</p>
                {% endif %}
            </div>
            <aside class="cart">
                <h3>Order Summary</h3>
                <div class="cart-line"><span>Subtotal</span><span>₹{{ subtotal }}</span></div>
                <div class="cart-line"><span>Delivery</span><span>₹{{ delivery_fee }}</span></div>
                <div class="cart-line"><span>Taxes</span><span>₹{{ taxes }}</span></div>
                <div class="cart-line cart-total"><span>Total</span><span>₹{{ total }}</span></div>
                {% if user %}
                    <a class="btn" href="/checkout" style="width:100%; text-align:center; margin-top:16px;">Proceed to Checkout</a>
                {% else %}
                    <a class="btn" href="/login" style="width:100%; text-align:center; margin-top:16px;">Login to Checkout</a>
                {% endif %}
            </aside>
        </div>

    {% elif page == 'checkout' %}
        <div class="checkout-wrap">
            <div class="checkout-grid">
                <div class="checkout-card">
                    <div class="tag">Secure Checkout</div>
                    <h2 style="font-size:34px; margin-bottom:8px;">Complete Your Order</h2>
                    <p style="color:#94a3b8; margin-bottom:20px;">Enter delivery details and choose a payment method.</p>

                    {% if error %}<div class="alert">{{ error }}</div>{% endif %}
                    {% if success %}<div class="alert success">{{ success }}</div>{% endif %}
                    {% if checkout_expired %}<div class="alert">Checkout expired after 5 minutes. Please add items again.</div>{% endif %}
                    {% if checkout_minutes_left is not none and cart_items %}<div class="payment-box" style="margin-bottom:16px;"><p><strong>Checkout timer:</strong> {{ checkout_minutes_left }} min {{ checkout_seconds_left }} sec left to place your order.</p></div>{% endif %}

                    <form method="POST" action="/checkout" class="checkout-form">
                        <div class="form-group">
                            <input type="text" name="full_name" placeholder="Full name" value="{{ user.name if user else '' }}" required>
                        </div><br>
                        <div class="form-group">
                            <input type="text" name="phone" placeholder="10-digit phone number" pattern="[0-9]{10}" maxlength="10" inputmode="numeric" required>
                        </div><br>
                        <div class="form-group">
                            <input type="text" name="city" placeholder="City" required>
                        </div><br>
                        <div class="form-group">
                            <textarea name="address" placeholder="Full delivery address" required></textarea>
                        </div><br>
                        <div class="form-group">
                            <select name="payment_method" required>
                                <option value="">Select payment method</option>
                                <option value="Cash on Delivery">Cash on Delivery</option>
                                <option value="UPI">UPI</option>
                                <option value="Card">Debit/Credit Card</option>
                            </select>
                        </div>
                        <div class="payment-box">
                            <p><strong>Note:</strong> Order window expires in 5 minutes. After that, checkout is cleared automatically.</p>
                        </div>
                        <button class="btn" type="submit" style="width:100%; margin-top:16px;">Place Order</button>
                    </form>
                </div>
                <aside class="cart">
                    <h3>Checkout Summary</h3>
                    {% if cart_items %}
                        {% for item in cart_items %}
                        <div class="cart-item">
                            <strong>{{ item.name }}</strong>
                            <div class="cart-line"><span>Qty</span><span>{{ item.qty }}</span></div>
                            <div class="cart-line"><span>Total</span><span>₹{{ item.line_total }}</span></div>
                        </div>
                        {% endfor %}
                    {% else %}
                        <p style="color:#94a3b8;">Your cart is empty.</p>
                    {% endif %}
                    <div class="cart-line"><span>Subtotal</span><span>₹{{ subtotal }}</span></div>
                    <div class="cart-line"><span>Delivery</span><span>₹{{ delivery_fee }}</span></div>
                    <div class="cart-line"><span>Taxes</span><span>₹{{ taxes }}</span></div>
                    <div class="cart-line cart-total"><span>Total</span><span>₹{{ total }}</span></div>
                </aside>
            </div>
        </div>

    {% elif page == 'admin' %}
        <div class="admin-wrap">
            <div class="admin-card">
                <div class="tag">Admin Panel</div>
                <h2 style="font-size:34px; margin-bottom:8px;">Manage Products</h2>
                <p style="color:#94a3b8; margin-bottom:20px;">Add or remove food items from the store.</p>
                <div class="admin-tabs">
                    <a class="btn btn-light" href="/admin">Products</a>
                    <a class="btn btn-light" href="/admin/orders">Orders</a>
                </div>
                {% if error %}<div class="alert">{{ error }}</div>{% endif %}
                {% if success %}<div class="alert success">{{ success }}</div>{% endif %}
                <div class="admin-grid">
                    <div class="info-box">
                        <h3 style="margin-bottom:16px;">Add Product</h3>
                        <form method="POST" action="/admin/add_food" class="admin-form">
                            <div class="form-group"><input type="text" name="name" placeholder="Food name" required></div>
                            <div class="form-group"><input type="text" name="restaurant" placeholder="Restaurant name" required></div>
                            <div class="form-group">
                                <select name="category" required>
                                    <option value="">Select category</option>
                                    {% for cat in categories %}
                                        {% if cat != "All" %}
                                            <option value="{{ cat }}">{{ cat }}</option>
                                        {% endif %}
                                    {% endfor %}
                                </select>
                            </div>
                            <div class="form-group"><input type="number" name="price" placeholder="Price" required></div>
                            <div class="form-group"><input type="text" name="rating" placeholder="Rating e.g. 4.5" required></div>
                            <div class="form-group"><input type="text" name="time" placeholder="Delivery time e.g. 20-25 min" required></div>
                            <div class="form-group"><input type="text" name="image" placeholder="Image URL" required></div>
                            <div class="form-group"><textarea name="description" class="description-box" placeholder="Product description" required></textarea></div>
                            <button class="btn" type="submit" style="width:100%;">Add Product</button>
                        </form>
                    </div>
                    <div class="info-box">
                        <h3 style="margin-bottom:16px;">All Products</h3>
                        {% if foods %}
                            {% for item in foods %}
                            <div class="food-row">
                                <div>
                                    <strong>{{ item.name }}</strong>
                                    <p style="color:#94a3b8; margin-top:4px;">{{ item.restaurant }} • {{ item.category }}</p>
                                    <p style="color:#94a3b8; margin-top:4px;">₹{{ item.price }} • ⭐ {{ item.rating }} • {{ item.time }}</p>
                                </div>
                                <form method="POST" action="/admin/delete_food/{{ item.id }}">
                                    <button class="btn btn-danger" type="submit">Delete</button>
                                </form>
                            </div>
                            {% endfor %}
                        {% else %}
                            <p class="empty-state">No products found.</p>
                        {% endif %}
                    </div>
                </div>
            </div>
        </div>

    {% elif page == 'admin_orders' %}
        <div class="admin-wrap">
            <div class="admin-card">
                <div class="tag">Admin Panel</div>
                <h2 style="font-size:34px; margin-bottom:8px;">All Orders</h2>
                <p style="color:#94a3b8; margin-bottom:20px;">View customer orders and open full order details.</p>
                <div class="admin-tabs">
                    <a class="btn btn-light" href="/admin">Products</a>
                    <a class="btn btn-light" href="/admin/orders">Orders</a>
                </div>
                <div class="info-box table-wrap">
                    {% if orders %}
                    <table>
                        <thead>
                            <tr>
                                <th>ID</th>
                                <th>Customer</th>
                                <th>Phone</th>
                                <th>Payment</th>
                                <th>Total</th>
                                <th>Created</th>
                                <th>Action</th>
                            </tr>
                        </thead>
                        <tbody>
                            {% for order in orders %}
                            <tr>
                                <td>#{{ order.id }}</td>
                                <td>{{ order.user_name }}<br><span style="color:#94a3b8; font-size:13px;">{{ order.user_email }}</span></td>
                                <td>{{ order.phone }}</td>
                                <td>{{ order.payment_method }}</td>
                                <td>₹{{ order.total }}</td>
                                <td>{{ order.created_at }}</td>
                                <td><a class="btn btn-light" href="/admin/orders/{{ order.id }}">View Details</a></td>
                            </tr>
                            {% endfor %}
                        </tbody>
                    </table>
                    {% else %}
                        <p class="empty-state">No orders found yet.</p>
                    {% endif %}
                </div>
            </div>
        </div>

    {% elif page == 'admin_order_detail' %}
        <div class="admin-wrap">
            <div class="admin-card">
                <div class="tag">Order Detail</div>
                <h2 style="font-size:34px; margin-bottom:8px;">Order #{{ order.id }}</h2>
                <p style="color:#94a3b8; margin-bottom:20px;">Customer and item details for this order.</p>
                <div class="admin-tabs">
                    <a class="btn btn-light" href="/admin">Products</a>
                    <a class="btn btn-light" href="/admin/orders">Back to Orders</a>
                </div>
                <div class="profile-grid">
                    <div class="info-box">
                        <h3 style="margin-bottom:16px;">Customer Info</h3>
                        <p><strong>Name:</strong> {{ order.user_name }}</p>
                        <p style="margin-top:10px;"><strong>Email:</strong> {{ order.user_email }}</p>
                        <p style="margin-top:10px;"><strong>Phone:</strong> {{ order.phone }}</p>
                        <p style="margin-top:10px;"><strong>Payment:</strong> {{ order.payment_method }}</p>
                        <p style="margin-top:10px;"><strong>Address:</strong> {{ order.address }}</p>
                        <p style="margin-top:10px;"><strong>Created:</strong> {{ order.created_at }}</p>
                    </div>
                    <div class="info-box">
                        <h3 style="margin-bottom:16px;">Bill Summary</h3>
                        <div class="cart-line"><span>Subtotal</span><span>₹{{ order.subtotal }}</span></div>
                        <div class="cart-line"><span>Delivery</span><span>₹{{ order.delivery_fee }}</span></div>
                        <div class="cart-line"><span>Taxes</span><span>₹{{ order.taxes }}</span></div>
                        <div class="cart-line cart-total"><span>Total</span><span>₹{{ order.total }}</span></div>
                    </div>
                </div>
                <div class="info-box" style="margin-top:20px;">
                    <h3 style="margin-bottom:16px;">Ordered Items</h3>
                    {% if order_items %}
                    <div class="table-wrap">
                        <table>
                            <thead>
                                <tr>
                                    <th>Food</th>
                                    <th>Price</th>
                                    <th>Qty</th>
                                    <th>Total</th>
                                </tr>
                            </thead>
                            <tbody>
                                {% for item in order_items %}
                                <tr>
                                    <td>{{ item.food_name }}</td>
                                    <td>₹{{ item.price }}</td>
                                    <td>{{ item.qty }}</td>
                                    <td>₹{{ item.line_total }}</td>
                                </tr>
                                {% endfor %}
                            </tbody>
                        </table>
                    </div>
                    {% else %}
                        <p class="empty-state">No items found for this order.</p>
                    {% endif %}
                </div>
            </div>
        </div>
    {% endif %}

    <div class="footer">QuickBite © 2026 • Flask + SQLite Food Delivery Website</div>
</body>
</html>
"""

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def init_db():
    db = get_db()
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user'
        )
        """
    )
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS foods (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            restaurant TEXT NOT NULL,
            category TEXT NOT NULL,
            price INTEGER NOT NULL,
            rating REAL NOT NULL,
            time TEXT NOT NULL,
            image TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT ''
        )
        """
    )
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            user_name TEXT NOT NULL,
            user_email TEXT NOT NULL,
            phone TEXT NOT NULL,
            address TEXT NOT NULL,
            payment_method TEXT NOT NULL,
            subtotal INTEGER NOT NULL,
            delivery_fee INTEGER NOT NULL,
            taxes INTEGER NOT NULL,
            total INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
        """
    )
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            food_id INTEGER NOT NULL,
            food_name TEXT NOT NULL,
            price INTEGER NOT NULL,
            qty INTEGER NOT NULL,
            line_total INTEGER NOT NULL,
            FOREIGN KEY(order_id) REFERENCES orders(id),
            FOREIGN KEY(food_id) REFERENCES foods(id)
        )
        """
    )
    db.commit()
    try:
        db.execute("ALTER TABLE foods ADD COLUMN description TEXT NOT NULL DEFAULT ''")
        db.commit()
    except sqlite3.OperationalError:
        pass
    seed_db()

def seed_db():
    db = get_db()
    user_count = db.execute("SELECT COUNT(*) as count FROM users").fetchone()["count"]
    food_count = db.execute("SELECT COUNT(*) as count FROM foods").fetchone()["count"]

    if user_count == 0:
        db.executemany(
            "INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
            [
                ("Demo User", "demo@quickbite.com", "123456", "user"),
                ("Admin", "admin@quickbite.com", "admin123", "admin"),
            ],
        )
    else:
        db.execute(
            "INSERT OR IGNORE INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
            ("Admin", "admin@quickbite.com", "admin123", "admin"),
        )
        db.execute(
            "UPDATE users SET name = ?, password = ?, role = ? WHERE email = ?",
            ("Admin", "admin123", "admin", "admin@quickbite.com"),
        )
        db.execute(
            "INSERT OR IGNORE INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
            ("Demo User", "demo@quickbite.com", "123456", "user"),
        )

    if food_count == 0:
        db.executemany(
            "INSERT INTO foods (name, restaurant, category, price, rating, time, image, description) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            [
                ("Margherita Pizza", "Pizza Hub", "Pizza", 299, 4.7, "25-30 min", "https://images.unsplash.com/photo-1513104890138-7c749659a591?auto=format&fit=crop&w=900&q=80", "Classic Margherita pizza topped with mozzarella cheese, tomato sauce, and herbs. A light, cheesy, and delicious option for every pizza lover."),
                ("Cheese Burger", "Burger Town", "Burger", 199, 4.5, "20-25 min", "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?auto=format&fit=crop&w=900&q=80", "Juicy grilled burger layered with cheese, fresh veggies, and house special sauce in a soft toasted bun."),
                ("Chicken Biryani", "Biryani House", "Biryani", 249, 4.8, "30-35 min", "https://images.unsplash.com/photo-1633945274405-b6c8069047b0?auto=format&fit=crop&w=900&q=80", "Flavorful chicken biryani cooked with aromatic basmati rice, rich spices, and tender chicken pieces for a satisfying meal."),
                ("Hakka Noodles", "China Bowl", "Chinese", 189, 4.4, "20-25 min", "https://images.unsplash.com/photo-1612929633738-8fe44f7ec841?auto=format&fit=crop&w=900&q=80", "Wok tossed Hakka noodles with crunchy vegetables and savory sauces, giving a smoky and delicious street style taste."),
                ("Healthy Salad", "Green Kitchen", "Healthy", 159, 4.3, "15-20 min", "https://images.unsplash.com/photo-1546793665-c74683f339c1?auto=format&fit=crop&w=900&q=80", "A fresh mix of lettuce, vegetables, and light dressing prepared for a healthy and refreshing meal option."),
                ("Chocolate Cake", "Sweet Tooth", "Dessert", 149, 4.9, "15-20 min", "https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=900&q=80", "Rich and moist chocolate cake layered with smooth chocolate cream, perfect for dessert lovers and special cravings."),
            ],
        )
    db.commit()

def get_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    return get_db().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()

def is_admin(user=None):
    user = user or get_user()
    return bool(user and user["role"] == "admin")

def save_order(user, phone, address, payment_method, items, subtotal, delivery_fee, taxes, total):
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO orders (user_id, user_name, user_email, phone, address, payment_method, subtotal, delivery_fee, taxes, total)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (user["id"], user["name"], user["email"], phone, address, payment_method, subtotal, delivery_fee, taxes, total),
    )
    order_id = cursor.lastrowid
    for item in items:
        db.execute(
            """
            INSERT INTO order_items (order_id, food_id, food_name, price, qty, line_total)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (order_id, item["id"], item["name"], item["price"], item["qty"], item["line_total"]),
        )
    db.commit()
    return order_id

def get_cart():
    return session.setdefault("cart", {})

def cart_count():
    return sum(get_cart().values())

def start_checkout_window():
    session["checkout_started_at"] = int(time.time())
    session.modified = True

def clear_checkout_window():
    session.pop("checkout_started_at", None)
    session.modified = True

def checkout_time_left():
    started_at = session.get("checkout_started_at")
    if not started_at:
        return None
    remaining = CHECKOUT_EXPIRY_SECONDS - (int(time.time()) - int(started_at))
    return max(0, remaining)

def cart_details():
    db = get_db()
    cart = get_cart()
    items = []
    subtotal = 0

    for item_id, qty in cart.items():
        food = db.execute("SELECT * FROM foods WHERE id = ?", (item_id,)).fetchone()
        if food:
            line_total = food["price"] * qty
            subtotal += line_total
            items.append(
                {
                    "id": food["id"],
                    "name": food["name"],
                    "restaurant": food["restaurant"],
                    "price": food["price"],
                    "qty": qty,
                    "line_total": line_total,
                }
            )

    delivery_fee = 40 if subtotal > 0 else 0
    taxes = int(subtotal * 0.05)
    total = subtotal + delivery_fee + taxes
    return items, subtotal, delivery_fee, taxes, total

@app.route("/")
def home():
    db = get_db()
    query = request.args.get("q", "").strip()
    selected_category = request.args.get("category", "All")

    sql = "SELECT * FROM foods WHERE 1=1"
    params = []

    if query:
        sql += " AND (name LIKE ? OR restaurant LIKE ?)"
        params.extend([f"%{query}%", f"%{query}%"])

    if selected_category and selected_category != "All":
        sql += " AND category = ?"
        params.append(selected_category)

    foods = db.execute(sql, params).fetchall()

    checkout_message = session.pop("checkout_message", None)
    return render_template_string(
        TEMPLATE,
        page="home",
        foods=foods,
        user=get_user(),
        cart_count=cart_count(),
        categories=CATEGORIES,
        query=query,
        selected_category=selected_category,
        success=checkout_message,
    )

@app.route("/product/<int:item_id>")
def product_detail(item_id):
    item = get_db().execute("SELECT * FROM foods WHERE id = ?", (item_id,)).fetchone()
    if not item:
        return "Product not found", 404

    return render_template_string(
        TEMPLATE,
        page="product_detail",
        item=item,
        user=get_user(),
        cart_count=cart_count(),
    )

@app.route("/signup", methods=["GET", "POST"])
def signup():
    error = None
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip()
        password = request.form["password"].strip()

        db = get_db()
        existing = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if existing:
            error = "Email already registered."
        else:
            db.execute(
                "INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, 'user')",
                (name, email, password),
            )
            db.commit()
            return redirect("/login?signup=1")

    return render_template_string(
        TEMPLATE,
        page="signup",
        error=error,
        user=get_user(),
        cart_count=cart_count(),
    )

@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    success = "Account created successfully. Please login." if request.args.get("signup") else None
    seed_db()

    if request.method == "POST":
        email = request.form["email"].strip()
        password = request.form["password"].strip()

        user = get_db().execute(
            "SELECT * FROM users WHERE email = ? AND password = ?",
            (email, password),
        ).fetchone()

        if user:
            session["user_id"] = user["id"]
            return redirect("/")
        else:
            error = "Invalid email or password."

    return render_template_string(
        TEMPLATE,
        page="login",
        error=error,
        success=success,
        user=get_user(),
        cart_count=cart_count(),
    )

@app.route("/logout")
def logout():
    session.pop("user_id", None)
    return redirect("/")

@app.route("/profile")
def profile():
    user = get_user()
    if not user:
        return redirect("/login")

    return render_template_string(
        TEMPLATE,
        page="profile",
        user=user,
        cart_count=cart_count(),
    )

@app.route("/add_to_cart/<int:item_id>", methods=["POST"])
def add_to_cart(item_id):
    user = get_user()
    if is_admin(user):
        return redirect("/admin")

    cart = get_cart()
    key = str(item_id)
    cart[key] = cart.get(key, 0) + 1
    session["cart"] = cart
    start_checkout_window()
    session.modified = True
    return redirect("/cart")

@app.route("/cart")
def cart():
    user = get_user()
    if is_admin(user):
        return redirect("/admin")

    items, subtotal, delivery_fee, taxes, total = cart_details()
    return render_template_string(
        TEMPLATE,
        page="cart",
        user=user,
        cart_count=cart_count(),
        cart_items=items,
        subtotal=subtotal,
        delivery_fee=delivery_fee,
        taxes=taxes,
        total=total,
    )

@app.route("/update_cart/<int:item_id>/<action>", methods=["POST"])
def update_cart(item_id, action):
    if is_admin():
        return redirect("/admin")

    cart = get_cart()
    key = str(item_id)

    if key in cart:
        if action == "increase":
            cart[key] += 1
        elif action == "decrease":
            cart[key] -= 1
            if cart[key] <= 0:
                cart.pop(key)

    session["cart"] = cart
    if cart:
        start_checkout_window()
    else:
        clear_checkout_window()
    session.modified = True
    return redirect("/cart")

@app.route("/remove_from_cart/<int:item_id>", methods=["POST"])
def remove_from_cart(item_id):
    if is_admin():
        return redirect("/admin")

    cart = get_cart()
    cart.pop(str(item_id), None)
    session["cart"] = cart
    if cart:
        start_checkout_window()
    else:
        clear_checkout_window()
    session.modified = True
    return redirect("/cart")

@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    user = get_user()
    if not user:
        return redirect("/login")
    if is_admin(user):
        return redirect("/admin")

    error = None
    success = None
    checkout_expired = False

    if not get_cart():
        clear_checkout_window()
    elif session.get("checkout_started_at") is None:
        start_checkout_window()

    time_left = checkout_time_left()
    if get_cart() and time_left == 0:
        session["cart"] = {}
        clear_checkout_window()
        session.modified = True
        checkout_expired = True

    items, subtotal, delivery_fee, taxes, total = cart_details()
    time_left = checkout_time_left() if items else None

    if request.method == "POST":
        phone = request.form["phone"].strip()
        address = request.form["address"].strip()
        payment_method = request.form["payment_method"].strip()

        if checkout_expired:
            error = "Checkout expired after 5 minutes. Please add items again."
        elif not phone.isdigit() or len(phone) != 10:
            error = "Phone number must be exactly 10 digits."
        elif not address:
            error = "Address is required."
        elif not payment_method:
            error = "Please select a payment method."
        elif not items:
            error = "Your cart is empty."
        else:
            save_order(user, phone, address, payment_method, items, subtotal, delivery_fee, taxes, total)
            session["cart"] = {}
            clear_checkout_window()
            session.modified = True
            items, subtotal, delivery_fee, taxes, total = cart_details()
            success = "Order is done successfully."
            session["checkout_message"] = "Order is done successfully."

    checkout_minutes_left = None if time_left is None else time_left // 60
    checkout_seconds_left = None if time_left is None else time_left % 60

    return render_template_string(
        TEMPLATE,
        page="checkout",
        user=user,
        cart_count=cart_count(),
        cart_items=items,
        subtotal=subtotal,
        delivery_fee=delivery_fee,
        taxes=taxes,
        total=total,
        error=error,
        success=success,
        checkout_expired=checkout_expired,
        checkout_minutes_left=checkout_minutes_left,
        checkout_seconds_left=checkout_seconds_left,
    )

@app.route("/admin")
def admin():
    user = get_user()
    if not user or user["role"] != "admin":
        return redirect("/login")

    foods = get_db().execute("SELECT * FROM foods ORDER BY id DESC").fetchall()
    return render_template_string(
        TEMPLATE,
        page="admin",
        user=user,
        cart_count=0,
        foods=foods,
        categories=CATEGORIES,
        error=None,
        success=None,
    )

@app.route("/admin/orders")
def admin_orders():
    user = get_user()
    if not is_admin(user):
        return redirect("/login")

    orders = get_db().execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
    return render_template_string(
        TEMPLATE,
        page="admin_orders",
        user=user,
        cart_count=0,
        orders=orders,
    )

@app.route("/admin/orders/<int:order_id>")
def admin_order_detail(order_id):
    user = get_user()
    if not is_admin(user):
        return redirect("/login")

    db = get_db()
    order = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if not order:
        abort(404)
    order_items = db.execute("SELECT * FROM order_items WHERE order_id = ? ORDER BY id ASC", (order_id,)).fetchall()
    return render_template_string(
        TEMPLATE,
        page="admin_order_detail",
        user=user,
        cart_count=0,
        order=order,
        order_items=order_items,
    )

@app.route("/admin/add_food", methods=["POST"])
def admin_add_food():
    user = get_user()
    if not user or user["role"] != "admin":
        return redirect("/login")

    db = get_db()
    db.execute(
        "INSERT INTO foods (name, restaurant, category, price, rating, time, image, description) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (
            request.form["name"].strip(),
            request.form["restaurant"].strip(),
            request.form["category"].strip(),
            int(request.form["price"]),
            float(request.form["rating"]),
            request.form["time"].strip(),
            request.form["image"].strip(),
            request.form["description"].strip(),
        ),
    )
    db.commit()
    return redirect("/admin")

@app.route("/admin/delete_food/<int:item_id>", methods=["POST"])
def admin_delete_food(item_id):
    user = get_user()
    if not user or user["role"] != "admin":
        return redirect("/login")

    db = get_db()
    db.execute("DELETE FROM foods WHERE id = ?", (item_id,))
    db.commit()
    return redirect("/admin")

with app.app_context():
    init_db()

if __name__ == "__main__":
    app.run(debug=True)