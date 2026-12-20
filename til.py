keyword = input("키워드: ")
with open("keywords.txt", "a", encoding="utf-8") as file: 
    file.write(keyword + "\n")
print("저장했어요", keyword)