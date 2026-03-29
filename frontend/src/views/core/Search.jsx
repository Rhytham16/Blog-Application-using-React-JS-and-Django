import { useEffect, useMemo, useState } from "react";
import Header from "../partials/Header";
import Footer from "../partials/Footer";
import { Link, useSearchParams } from "react-router-dom";
import moment from "moment";

import apiInstance from "../../utils/axios";

function Search() {
    const [posts, setPosts] = useState([]);
    const [searchParams, setSearchParams] = useSearchParams();
    const [query, setQuery] = useState(searchParams.get("q") || "");

    useEffect(() => {
        apiInstance.get("post/list/").then((response) => {
            setPosts(response.data);
        });
    }, []);

    useEffect(() => {
        setQuery(searchParams.get("q") || "");
    }, [searchParams]);

    const filteredPosts = useMemo(() => {
        const normalizedQuery = query.trim().toLowerCase();
        if (!normalizedQuery) {
            return posts;
        }

        return posts.filter((post) => {
            const haystack = [post.title, post.description, post.tags, post.category?.title, post.profile?.full_name].join(" ").toLowerCase();
            return haystack.includes(normalizedQuery);
        });
    }, [posts, query]);

    const handleSearchSubmit = (event) => {
        event.preventDefault();
        const normalizedQuery = query.trim();
        setSearchParams(normalizedQuery ? { q: normalizedQuery } : {});
    };

    return (
        <div>
            <Header />
            <section className="p-0">
                <div className="container">
                    <div className="row">
                        <div className="col">
                            <h2 className="text-start d-block mt-1">
                                <i className="fas fa-search"></i> Search Articles
                            </h2>
                            <form onSubmit={handleSearchSubmit}>
                                <input type="text" className="form-control" placeholder="Search all articles" value={query} onChange={(e) => setQuery(e.target.value)} />
                            </form>
                        </div>
                    </div>
                </div>
            </section>

            <section className="pt-4 pb-0 mt-4">
                <div className="container">
                    <div className="row">
                        {filteredPosts.map((p) => (
                            <div className="col-sm-6 col-lg-3" key={p.id}>
                                <div className="card mb-4">
                                    <div className="card-fold position-relative">
                                        <img className="card-img" style={{ width: "100%", height: "160px", objectFit: "cover" }} src={p.image} alt={p.title} />
                                    </div>
                                    <div className="card-body px-3 pt-3">
                                        <h4 className="card-title">
                                            <Link to={`/${p.slug}/`} className="btn-link text-reset stretched-link fw-bold text-decoration-none">
                                                {p.title?.slice(0, 32) + "..."}
                                            </Link>
                                        </h4>
                                        <ul className="mt-3 list-style-none" style={{ listStyle: "none" }}>
                                            <li>
                                                <span className="text-dark text-decoration-none">
                                                    <i className="fas fa-user"></i> {p.profile?.full_name}
                                                </span>
                                            </li>
                                            <li className="mt-2">
                                                <i className="fas fa-calendar"></i> {moment(p.date).format("DD MMM, YYYY")}
                                            </li>
                                            <li className="mt-2">
                                                <i className="fas fa-eye"></i> {p.view} Views
                                            </li>
                                        </ul>
                                    </div>
                                </div>
                            </div>
                        ))}

                        {filteredPosts.length === 0 && <p>No articles matched your search.</p>}
                    </div>
                </div>
            </section>

            <Footer />
        </div>
    );
}

export default Search;
