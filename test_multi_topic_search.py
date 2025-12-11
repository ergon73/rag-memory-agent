#!/usr/bin/env python3
"""
Тест поиска по нескольким темам одновременно
"""

from rag_agent import RAGAgent

def test_multi_topic_search():
    """Тестирование поиска, который может найти информацию из разных тем"""
    agent = RAGAgent()
    
    # Примеры вопросов, которые могут найти информацию из обеих тем
    queries = [
        "Что общего между Python и Linux?",
        "Как Python используется в Linux системах?",
        "Какие операционные системы поддерживают Python?",
        "Сравни Python и Linux: что это такое?",
        "Язык программирования и операционная система - в чем разница?",
        "Что такое Python и на каких системах он работает?",
    ]
    
    print("="*60)
    print("ТЕСТИРОВАНИЕ ПОИСКА ПО НЕСКОЛЬКИМ ТЕМАМ")
    print("="*60)
    
    for query in queries:
        print(f"\n{'='*60}")
        print(f"Запрос: {query}")
        print(f"{'='*60}")
        
        # Прямой поиск в базе
        results = agent.vectorstore.similarity_search(query, k=5)
        print(f"Найдено документов: {len(results)}")
        
        # Проверяем, из каких тем документы
        python_count = sum(1 for r in results if 'python' in r.page_content.lower() or 'питон' in r.page_content.lower())
        linux_count = sum(1 for r in results if 'linux' in r.page_content.lower() or 'линукс' in r.page_content.lower())
        
        print(f"Документов о Python: {python_count}")
        print(f"Документов о Linux: {linux_count}")
        
        if python_count > 0 and linux_count > 0:
            print("✅ Найдены документы из ОБЕИХ тем!")
        elif python_count > 0:
            print("⚠️ Найдены только документы о Python")
        elif linux_count > 0:
            print("⚠️ Найдены только документы о Linux")
        
        print("\nПервые 150 символов каждого результата:")
        for i, doc in enumerate(results[:3], 1):
            print(f"\n{i}. {doc.page_content[:150]}...")

if __name__ == "__main__":
    test_multi_topic_search()

