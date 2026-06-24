import requests
import streamlit as st

from config import settings


st.set_page_config(
    page_title="Enterprise Knowledge RAG",
    page_icon="📚",
    layout="wide",
)

API_TIMEOUT = 300


def api_get(path: str, timeout: int = 30):
    return requests.get(f"{settings.api_base_url}{path}", timeout=timeout)


def api_post(path: str, payload: dict, timeout: int = API_TIMEOUT):
    return requests.post(
        f"{settings.api_base_url}{path}",
        json=payload,
        timeout=timeout,
    )


def api_delete(path: str, timeout: int = 30):
    return requests.delete(f"{settings.api_base_url}{path}", timeout=timeout)


def format_status(status: str) -> str:
    return status.replace("_", " ").title()


def load_health() -> dict | None:
    try:
        response = api_get("/health/ready", timeout=10)
        return response.json() if response.ok else None
    except requests.RequestException:
        return None


def load_stats() -> dict:
    response = api_get("/documents/stats")
    if response.ok:
        return response.json()
    return {"total_documents": 0, "total_chunks": 0}


def load_documents() -> list[dict]:
    response = api_get("/documents")
    return response.json() if response.ok else []


st.sidebar.title("Knowledge RAG")
st.sidebar.caption("Enterprise AI assistant demo")

page = st.sidebar.radio(
    "Navigation",
    ["Overview", "Ask", "Ingest", "Documents", "History"],
)

st.sidebar.divider()

health = load_health()

if health:
    if health["status"] == "ready":
        st.sidebar.success("System ready")
    else:
        st.sidebar.warning("System not ready")

    st.sidebar.markdown(f"Database: `{health['database']}`")
    st.sidebar.markdown(f"Ollama: `{health['ollama']}`")
else:
    st.sidebar.error("Backend unavailable")

st.sidebar.divider()
st.sidebar.caption("FastAPI · PostgreSQL · pgvector · Redis · Ollama · Streamlit")


if page == "Overview":
    st.title("Enterprise Knowledge RAG Platform")
    st.markdown(
        """
        Production-style Retrieval-Augmented Generation platform for indexing
        technical documentation and answering questions with grounded citations.
        """
    )

    stats = load_stats()
    documents = load_documents()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Indexed Documents", stats["total_documents"])
    col2.metric("Stored Chunks", stats["total_chunks"])
    col3.metric("Knowledge Sources", len(documents))
    col4.metric("Retrieval", "Vector Search")

    st.caption(
        "Domains: Infrastructure • AI Engineering • Machine Learning • Data Engineering"
    )

    st.divider()

    left, right = st.columns([1.2, 1])

    with left:
        st.subheader("Platform capabilities")
        st.markdown(
            """
            - Ingests public documentation pages
            - Extracts article content with Trafilatura
            - Splits content into retrieval chunks
            - Generates embeddings with Ollama
            - Stores vectors in PostgreSQL with pgvector
            - Retrieves relevant sources with semantic search
            - Generates citation-grounded answers
            - Tracks document status and chat history
            """
        )

    with right:
        st.subheader("Demo questions")
        st.markdown(
            """
            - What is a Kubernetes Service?
            - What are Kubernetes Service types?
            - How does Docker networking work?
            - What are FastAPI path parameters?
            - What is retrieval augmented generation?
            - What is Apache Airflow?
            - What is supervised learning?
            """
        )

    st.divider()

    st.subheader("System architecture")
    st.code(
        """
Streamlit Frontend
        ↓
FastAPI Backend
        ↓
RAG Pipeline
   ├── Web Ingestion
   ├── Text Chunking
   ├── Embedding Generation
   ├── pgvector Search
   └── LLM Generation
        ↓
PostgreSQL + pgvector
        ↓
Redis / RQ Worker
        """,
        language="text",
    )


elif page == "Ask":
    st.title("Ask the Knowledge Base")
    st.caption("Query indexed documents and inspect the retrieved sources.")

    with st.form("ask_form"):
        question = st.text_area(
            "Question",
            value="What is retrieval augmented generation?",
            height=110,
        )

        top_k = st.slider(
            "Retrieved sources",
            min_value=1,
            max_value=10,
            value=3,
        )

        submitted = st.form_submit_button("Generate Answer")

    if submitted:
        if not question.strip():
            st.warning("Please enter a question.")
        else:
            with st.spinner("Retrieving sources and generating answer..."):
                response = api_post(
                    "/chat/query",
                    {"question": question, "top_k": top_k},
                )

            if response.ok:
                result = response.json()
                sources = result.get("sources", [])

                if sources:
                    avg_confidence = (
                        sum(source.get("score", 0) for source in sources)
                        / len(sources)
                    ) * 100
                else:
                    avg_confidence = 0

                col1, col2 = st.columns(2)
                col1.metric("Retrieved Sources", len(sources))
                col2.metric("Average Confidence", f"{avg_confidence:.1f}%")

                st.subheader("Answer")
                st.markdown(result["answer"])

                st.subheader("Retrieved Sources")

                if not sources:
                    st.info("No relevant sources were found.")

                for source in sources:
                    score_percent = source.get("score", 0) * 100

                    with st.container(border=True):
                        st.markdown(
                            f"**Source {source.get('source_number')}** "
                            f"· Confidence `{score_percent:.1f}%`"
                        )
                        st.markdown(f"**URL:** {source.get('source_url')}")
                        st.markdown("**Preview**")
                        st.write(source.get("preview"))
            else:
                st.error("Query failed.")
                st.text(response.text)


elif page == "Ingest":
    st.title("Ingest Documentation")
    st.caption("Add public technical documentation to the knowledge base.")

    with st.form("ingest_form"):
        title = st.text_input("Document title", value="Kubernetes Services")

        source_url = st.text_input(
            "Source URL",
            value="https://kubernetes.io/docs/concepts/services-networking/service/",
        )

        source_type = st.selectbox("Source type", options=["web"])

        submitted = st.form_submit_button("Index Document")

    if submitted:
        if not title.strip() or not source_url.strip():
            st.warning("Please provide both title and URL.")
        else:
            with st.spinner("Queueing document ingestion..."):
                response = api_post(
                    "/documents/ingest-async",
                    {
                        "title": title,
                        "source_url": source_url,
                        "source_type": source_type,
                    },
                )

            if response.ok:
                st.success("Document ingestion started.")
                st.json(response.json())
                st.info("Open the Documents page and refresh to monitor indexing status.")
            else:
                st.error("Ingestion failed.")
                st.text(response.text)

    st.divider()

    st.subheader("Suggested demo sources")

    examples = [
        (
            "Kubernetes Services",
            "https://kubernetes.io/docs/concepts/services-networking/service/",
        ),
        (
            "Kubernetes Deployments",
            "https://kubernetes.io/docs/concepts/workloads/controllers/deployment/",
        ),
        (
            "Docker Networking",
            "https://docs.docker.com/engine/network/",
        ),
        (
            "FastAPI Path Parameters",
            "https://fastapi.tiangolo.com/tutorial/path-params/",
        ),
        (
            "LangChain RAG Tutorial",
            "https://python.langchain.com/docs/tutorials/rag/",
        ),
        (
            "Apache Airflow Overview",
            "https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/overview.html",
        ),
    ]

    for name, url in examples:
        with st.container(border=True):
            st.markdown(f"**{name}**")
            st.code(url, language="text")


elif page == "Documents":
    st.title("Document Dashboard")
    st.caption("Manage indexed knowledge sources and monitor ingestion status.")

    if st.button("Refresh"):
        st.rerun()

    stats = load_stats()
    documents = load_documents()

    col1, col2 = st.columns(2)
    col1.metric("Indexed Documents", stats["total_documents"])
    col2.metric("Stored Chunks", stats["total_chunks"])

    st.divider()

    if not documents:
        st.info("No documents indexed yet.")

    for document in documents:
        with st.container(border=True):
            header_col, action_col = st.columns([4, 1])

            with header_col:
                st.subheader(document["title"])
                st.markdown(f"**Status:** {format_status(document['status'])}")
                st.markdown(f"**Source:** {document['source_url']}")
                st.markdown(f"**Created:** {document['created_at']}")
                st.markdown(f"**Document ID:** `{document['id']}`")

            chunks_response = api_get(f"/documents/{document['id']}/chunks")

            if chunks_response.ok:
                chunks = chunks_response.json()
                st.markdown(f"**Chunks:** {len(chunks)}")
            else:
                st.warning("Could not load chunks.")

            with action_col:
                if st.button("Delete", key=f"delete_{document['id']}"):
                    delete_response = api_delete(f"/documents/{document['id']}")

                    if delete_response.ok:
                        st.success("Deleted.")
                        st.rerun()
                    else:
                        st.error(delete_response.text)


elif page == "History":
    st.title("Chat History")
    st.caption("Review previous questions, answers, and retrieved sources.")

    if st.button("Clear Chat History"):
        delete_response = api_delete("/chat/history")

        if delete_response.ok:
            st.success("Chat history cleared.")
            st.rerun()
        else:
            st.error(delete_response.text)

    history_response = api_get("/chat/history")

    if history_response.ok:
        history = history_response.json()

        if not history:
            st.info("No chat history yet.")

        for item in history:
            with st.container(border=True):
                st.markdown(f"### {item['question']}")
                st.caption(item["created_at"])

                st.markdown("**Answer**")
                st.write(item["answer"])

                sources = item.get("sources", {}).get("items", [])

                if sources:
                    st.markdown("**Sources**")

                for source in sources:
                    with st.expander(
                        f"Source {source.get('source_number')} | Score {source.get('score')}"
                    ):
                        st.write(source.get("preview"))
                        st.markdown(f"URL: {source.get('source_url')}")
    else:
        st.error("Could not load chat history.")