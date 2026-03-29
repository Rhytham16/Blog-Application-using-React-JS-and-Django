import { useState, useEffect } from "react";
import Header from "../partials/Header";
import Footer from "../partials/Footer";
import { Link } from "react-router-dom";
import moment from "moment";

import apiInstance from "../../utils/axios";
import useUserData from "../../plugin/useUserData";
import Toast from "../../plugin/Toast";

function Index() {
    const [posts , setPosts] = useState([]);
    const [ category, setCategory] = useState([]);
    const userData = useUserData();

    const fetchPosts = async () => {
        try {
            const response_post = await apiInstance.get("/post/list/");
            const response_category = await apiInstance.get("/post/category/list/");
            setPosts(response_post.data);
            setCategory(response_category.data);
        } catch (error) {
            console.log(error)
        }
    };

    // to fetch posts when the page loads
    useEffect(() => {
        fetchPosts();
    }, []);

    const handleLikePost = async (postId) => {
        if (!userData?.user_id) {
            Toast("error", "Please log in to like posts.", "");
            return;
        }

        try {
            const json = {
                user_id: userData.user_id,
                post_id: postId,
            };

            const response = await apiInstance.post("post/like-post/", json);
            Toast("success", response.data.message, "");
            fetchPosts();
        } catch (error) {
            console.log(error);
            Toast("error", "Unable to like this post.", "");
        }
    };

    const handleBookmarkPost = async (postId) => {
        if (!userData?.user_id) {
            Toast("error", "Please log in to bookmark posts.", "");
            return;
        }

        try {
            const json = {
                user_id: userData.user_id,
                post_id: postId,
            };

            const response = await apiInstance.post("post/bookmark-post/", json);
            Toast("success", response.data.message, "");
            fetchPosts();
        } catch (error) {
            console.log(error);
            Toast("error", "Unable to bookmark this post.", "");
        }
    };


    const itemsPerPage = 4;
    const [currentPage, setCurrentPage] = useState(1);
    const [popularCurrentPage, setPopularCurrentPage] = useState(1);
    
    const indexOfLastItem = currentPage * itemsPerPage;
    const indexOfFirstItem = indexOfLastItem - itemsPerPage;
    const postItems = posts.slice(indexOfFirstItem, indexOfLastItem);
    const totalPages = Math.ceil(posts.length / itemsPerPage);
    const pageNumbers= Array.from({ length: totalPages }, (_, i) => i + 1);
    const sortedPopularPosts = [...posts].sort((a, b) => (b.view || 0) - (a.view || 0));
    const popularIndexOfLastItem = popularCurrentPage * itemsPerPage;
    const popularIndexOfFirstItem = popularIndexOfLastItem - itemsPerPage;
    const popularPosts = sortedPopularPosts.slice(popularIndexOfFirstItem, popularIndexOfLastItem);
    const popularTotalPages = Math.ceil(sortedPopularPosts.length / itemsPerPage);
    const popularPageNumbers = Array.from({ length: popularTotalPages }, (_, i) => i + 1);

    return (
        <div>
            <Header />
            <section className="p-0">
                <div className="container">
                    <div className="row">
                        <div className="col">
                            <a href="#" className="d-block card-img-flash">
                                <img src="assets/images/adv-3.png" alt="" />
                            </a>
                            <h2 className="text-start d-block mt-1">Trending Articles 🔥</h2>
                        </div>
                    </div>
                </div>
            </section>

            <section className="pt-4 pb-0">
                <div className="container">
                    <div className="row">
                        {postItems?.map((p, index) => (
                            <div className="col-sm-6 col-lg-3" key={index}>
                                <div className="card mb-4">
                                    <div className="card-fold position-relative">
                                        <img className="card-img" style={{ width: "100%", height: "160px", objectFit: "cover" }} src={p.image} alt={p.title} />
                                    </div>
                                    <div className="card-body px-3 pt-3">
                                        <h4 className="card-title">
                                            <Link to={`${p.slug}`} className="btn-link text-reset stretched-link fw-bold text-decoration-none">
                                                {p.title?.slice(0, 32) + "..."}
                                            </Link>
                                        </h4>
                                        <button type="button" onClick={() => handleBookmarkPost(p.id)} style={{ border: "none", background: "none" }}>
                                            <i className="fas fa-bookmark text-danger"></i>
                                        </button>
                                        <button onClick={() => handleLikePost(p.id)} style={{ border: "none", background: "none" }}>
                                            <i className="fas fa-thumbs-up text-primary"></i>
                                        </button>{" "}
                                        {p.likes?.length}
                                        <ul className="mt-3 list-style-none" style={{ listStyle: "none" }}>
                                            <li>
                                                <a href="#" className="text-dark text-decoration-none">
                                                    <i className="fas fa-user"></i> {p.profile?.full_name}
                                                </a>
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
                    </div>
                    <nav className="d-flex mt-5">
                        <ul className="pagination">
                            <li className={`page-item ${currentPage === 1 ? "disabled" : ""}`}>
                                <button className="page-link me-1" onClick={() => setCurrentPage(currentPage - 1)}>
                                    <i className="ci-arrow-left me-2" />
                                    Previous
                                </button>
                            </li>
                        </ul>
                        <ul className="pagination">
                            {pageNumbers.map((number) => (
                                <li key={number} className={`page-item ${currentPage === number ? "active" : ""}`}>
                                    <button className="page-link" onClick={() => setCurrentPage(number)}>
                                        {number}
                                    </button>
                                </li>
                            ))}
                        </ul>

                        <ul className="pagination">
                            <li className={`page-item ${currentPage === totalPages ? "disabled" : ""}`}>
                                <button className="page-link ms-1" onClick={() => setCurrentPage(currentPage + 1)}>
                                    Next
                                    <i className="ci-arrow-right ms-3" />
                                </button>
                            </li>
                        </ul>
                    </nav>
                </div>
            </section>

            <section id="categories" className="bg-light pt-5 pb-5 mb-3 mt-3">
                <div className="container">
                    <div className="row g-0">
                        <div className="col-12 ">
                            <div className="mb-4">
                                <h2>Categories</h2>
                            </div>
                            <div className="d-flex flex-wrap justify-content-between">
                                {category?.map((c, index) => (
                                    <div className="mt-2" key={index}>
                                        <Link to={`/category/${c.slug}/`}>
                                            <div className="card bg-transparent">
                                                <img className="card-img" src={c.image} style={{ width: "150px", height: "80px", objectFit: "cover" }} alt="card image" />
                                                <div className="d-flex flex-column align-items-center mt-3 pb-2">
                                                    <h5 className="mb-0">{c.title}</h5>
                                                    <small>{c.post_count} Articles</small>
                                                </div>
                                            </div>
                                        </Link>
                                    </div>
                                ))}
                            </div>
                        </div>
                    </div>
                </div>
            </section>

            <section className="p-0">
                <div className="container">
                    <div className="row">
                        <div className="col">
                            <a href="#" className="d-block card-img-flash">
                                <img src="assets/images/adv-3.png" alt="" />
                            </a>
                            <h2 className="text-start d-block mt-1">Popular Articles 🕒</h2>
                        </div>
                    </div>
                </div>
            </section>

            <section className="pt-4 pb-0">
                <div className="container">
                    <div className="row">
                        {popularPosts?.map((p, index) => (
                            <div className="col-sm-6 col-lg-3" key={index}>
                                <div className="card mb-4">
                                    <div className="card-fold position-relative">
                                        <img className="card-img" style={{ width: "100%", height: "160px", objectFit: "cover" }} src={p.image} alt={p.title} />
                                    </div>
                                    <div className="card-body px-3 pt-3">
                                        <h4 className="card-title">
                                            <Link to={`${p.slug}`} className="btn-link text-reset stretched-link fw-bold text-decoration-none">
                                                {p.title?.slice(0, 32) + "..."}
                                            </Link>
                                        </h4>
                                        <ul className="mt-3 list-style-none" style={{ listStyle: "none" }}>
                                            <li>
                                                <a href="#" className="text-dark text-decoration-none">
                                                    <i className="fas fa-user"></i> {p.profile?.full_name}
                                                </a>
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
                    </div>
                    <nav className="d-flex mt-2">
                        <ul className="pagination">
                            <li className={`page-item ${popularCurrentPage === 1 ? "disabled" : ""}`}>
                                <button className="page-link me-1" onClick={() => setPopularCurrentPage(popularCurrentPage - 1)}>
                                    <i className="ci-arrow-left me-2" />
                                    Previous
                                </button>
                            </li>
                        </ul>
                        <ul className="pagination">
                            {popularPageNumbers.map((number) => (
                                <li key={number} className={`page-item ${popularCurrentPage === number ? "active" : ""}`}>
                                    <button className="page-link" onClick={() => setPopularCurrentPage(number)}>
                                        {number}
                                    </button>
                                </li>
                            ))}
                        </ul>
                        <ul className="pagination">
                            <li className={`page-item ${popularCurrentPage === popularTotalPages ? "disabled" : ""}`}>
                                <button className="page-link ms-1" onClick={() => setPopularCurrentPage(popularCurrentPage + 1)}>
                                    Next
                                    <i className="ci-arrow-right ms-3" />
                                </button>
                            </li>
                        </ul>
                    </nav>
                </div>
            </section>

            <Footer />
        </div>
    );
}

export default Index;
