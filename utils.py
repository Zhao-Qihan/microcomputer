from langchain_community.llms import Tongyi
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.chains import ConversationalRetrievalChain

def qa_agent(mcu_model, question, memory, api_key):
    #加载：把读取到内存的文件内容写入本地文件，然后把路径给加载器
    #file_content = uploaded_file.read()   #返回bytes，二进制数据
    #temp_file_path = "temp.pdf"
    #with open(temp_file_path, "wb") as temp_file:
    #    temp_file.write(file_content)
    pdf_map = {"STC89C51": "./STC89C51.pdf",
               "STC15": "./STC15.pdf",
               "STM32": "./STM32.pdf"}
    pdf_path = pdf_map.get(mcu_model)
    loader = PyPDFLoader(pdf_path)
    docs = loader.load()

    #切块
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=50,
        separators=["\n", "。", "！", "？", "，", "、", ""]
    )
    texts = text_splitter.split_documents(docs)

    #嵌入
    embeddings_model = DashScopeEmbeddings(model="text-embedding-v2",
                                           dashscope_api_key=api_key)

    #储存
    db = FAISS.from_documents(texts, embeddings_model)
    retriever = db.as_retriever()

    #大模型
    model = Tongyi(model="qwen-plus",
                   dashscope_api_key=api_key)

    #对话链
    qa = ConversationalRetrievalChain.from_llm(
        llm=model,
        retriever=retriever,
        memory=memory
    )

    result = qa.invoke({"chat_history": memory, "question": question})
    return result