import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import difflib


class MovieRecommender:
    def __init__(self, movies_df):
        """
        Initialize the movie recommender with a DataFrame containing movie data.

        Args:
            movies_df: DataFrame with columns including 'title', 'genres', 'keywords', etc.
        """
        self.movies_df = movies_df.copy()
        self.tfidf_matrix = None
        self.similarity_matrix = None

    def preprocess_data(self):
        """Preprocess movie data for recommendation engine."""
        # Fill missing values
        self.movies_df['genres'] = self.movies_df['genres'].fillna('')
        self.movies_df['keywords'] = self.movies_df['keywords'].fillna('')
        self.movies_df['overview'] = self.movies_df['overview'].fillna('')
        self.movies_df['cast'] = self.movies_df['cast'].fillna('')
        self.movies_df['director'] = self.movies_df['director'].fillna('')

        # Create combined features for content-based filtering
        self.movies_df['combined_features'] = (
                self.movies_df['genres'] + ' ' +
                self.movies_df['keywords'] + ' ' +
                self.movies_df['overview'] + ' ' +
                self.movies_df['cast'] + ' ' +
                self.movies_df['director']
        )

        # Convert to lowercase and remove special characters
        self.movies_df['combined_features'] = self.movies_df['combined_features'].str.lower()
        self.movies_df['combined_features'] = self.movies_df['combined_features'].str.replace(r'[^\w\s]', ' ')

    def build_tfidf_matrix(self):
        """Build TF-IDF matrix from combined features."""
        tfidf = TfidfVectorizer(stop_words='english')
        self.tfidf_matrix = tfidf.fit_transform(self.movies_df['combined_features'])

    def compute_similarity(self):
        """Compute cosine similarity matrix."""
        self.similarity_matrix = cosine_similarity(self.tfidf_matrix)

    def get_recommendations(self, movie_title, top_n=5):
        """
        Get movie recommendations based on similarity.

        Args:
            movie_title: Title of the movie to base recommendations on
            top_n: Number of recommendations to return

        Returns:
            List of recommended movie titles
        """
        # Find the closest matching movie title
        all_titles = self.movies_df['title'].tolist()
        closest_match = difflib.get_close_matches(movie_title, all_titles, n=1, cutoff=0.6)

        if not closest_match:
            return f"Movie '{movie_title}' not found in database."

        movie_idx = self.movies_df[self.movies_df['title'] == closest_match[0]].index[0]

        # Get similarity scores for this movie
        similarity_scores = list(enumerate(self.similarity_matrix[movie_idx]))

        # Sort by similarity (descending)
        sorted_movies = sorted(similarity_scores, key=lambda x: x[1], reverse=True)

        # Get top N similar movies (excluding the input movie itself)
        recommendations = []
        for idx, score in sorted_movies[1:top_n + 1]:
            recommendations.append({
                'title': self.movies_df.iloc[idx]['title'],
                'similarity_score': round(score, 3),
                'genres': self.movies_df.iloc[idx]['genres']
            })

        return recommendations


def create_sample_dataset():
    """Create a sample movie dataset for demonstration."""
    data = {
        'title': [
            'The Shawshank Redemption', 'The Godfather', 'The Dark Knight',
            'Pulp Fiction', 'Inception', 'The Matrix', 'Forrest Gump',
            'Fight Club', 'The Silence of the Lambs', 'Gladiator',
            'Titanic', 'The Lion King', 'The Avengers', 'Jurassic Park',
            'Star Wars: Episode IV', 'Back to the Future', 'The Terminator',
            'Alien', 'Blade Runner', 'The Wizard of Oz'
        ],
        'genres': [
            'Drama Crime', 'Crime Drama', 'Action Crime Drama',
            'Crime Drama Thriller', 'Action Sci-Fi', 'Action Sci-Fi',
            'Drama Romance', 'Drama', 'Crime Drama Thriller',
            'Action Drama', 'Drama Romance', 'Animation Adventure',
            'Action Sci-Fi', 'Action Adventure Sci-Fi',
            'Action Adventure Sci-Fi', 'Adventure Comedy Sci-Fi',
            'Action Sci-Fi', 'Horror Sci-Fi', 'Action Sci-Fi',
            'Adventure Fantasy'
        ],
        'keywords': [
            'prison escape redemption friendship hope',
            'mafia family power crime revenge',
            'chaos hero villain justice moral',
            'crime nonlinear storytelling dark humor',
            'dream heist subconscious reality',
            'virtual reality simulation rebellion freedom',
            'life journey love friendship 1960s',
            'anarchy masculinity consumer society',
            'serial killer fbi psychological thriller',
            'revenge ancient rome arena glory',
            'ship romance disaster class',
            'pride family loss coming of age',
            'superhero team alien invasion',
            'dinosaur genetic engineering island adventure',
            'galactic war rebellion space opera',
            'time travel teenager 1950s 1980s',
            'robot apocalypse future war',
            'space horror alien xenomorph',
            'future dystopia android detective',
            'tornado oz journey home'
        ],
        'overview': [
            'Two imprisoned men bond over a number of years, finding solace and eventual redemption through acts of common decency.',
            'The aging patriarch of an organized crime dynasty transfers control of his clandestine empire to his reluctant son.',
            'When the menace known as the Joker wreaks havoc and chaos on the people of Gotham, Batman must accept one of the greatest psychological and physical tests of his ability to fight injustice.',
            'The lives of two mob hitmen, a boxer, a gangster and his wife, and a pair of diner bandits intertwine in four tales of violence and redemption.',
            'A thief who steals corporate secrets through the use of dream-sharing technology is given the inverse task of planting an idea into the mind of a C.E.O.',
            'A computer hacker learns from mysterious rebels about the true nature of his reality and his role in the war against its controllers.',
            'The presidencies of Kennedy and Johnson, the Vietnam War, the Watergate scandal and other historical events unfold from the perspective of an Alabama man with an IQ of 75.',
            'An insomniac office worker and a devil-may-care soap maker form an underground fight club that evolves into much more.',
            'A young FBI cadet must receive the help of an incarcerated and manipulative cannibal killer to help catch another serial killer.',
            'A former Roman General sets out to exact vengeance against the corrupt emperor who murdered his family and sent him into slavery.',
            'A seventeen-year-old aristocrat falls in love with a kind but poor artist aboard the luxurious, ill-fated R.M.S. Titanic.',
            'Lion prince Simba and his father are targeted by his bitter uncle, who wants to ascend the throne himself.',
            'Earth\'s mightiest heroes must come together and learn to fight as a team if they are to stop the mischievous Loki and his alien army from enslaving humanity.',
            'A pragmatic paleontologist touring an almost complete theme park on an island in Central America is tricked into believing that the attractions are real and returns to work there.',
            'Luke Skywalker joins forces with a Jedi Knight, a cocky pilot, a Wookiee and two droids to save the galaxy.',
            'Marty McFly, a 17-year-old high school student, is accidentally sent thirty years into the past in a time-traveling DeLorean.',
            'A human soldier is sent from the year 2029 to 1984 to stop an almost indestructible cyborg assassin.',
            'After a space merchant vessel receives an unknown transmission as a distress call, one of the crew is attacked by a mysterious life form.',
            'A blade runner must pursue and terminate four replicants who stole a ship in space and have returned to Earth to find their creator.',
            'Dorothy Gale is swept away from her Kansas farm to the magical Land of Oz.'
        ],
        'cast': [
            'Tim Robbins Morgan Freeman', 'Marlon Brando Al Pacino', 'Christian Bale Heath Ledger',
            'John Travolta Samuel L. Jackson', 'Leonardo DiCaprio Joseph Gordon-Levitt',
            'Keanu Reeves Laurence Fishburne', 'Tom Hanks Robin Wright',
            'Brad Pitt Edward Norton', 'Jodie Foster Anthony Hopkins', 'Russell Crowe Joaquin Phoenix',
            'Leonardo DiCaprio Kate Winsles', 'Matthew Broderick Jeremy Irons',
            'Robert Downey Jr. Chris Evans', 'SamNeill Jeff Goldblum',
            'Mark Hamill Harrison Ford', 'Michael J. Fox Christopher Lloyd',
            'Arnold Schwarzenegger Linda Hamilton', 'Sigourney Weaver Tom Skerritt',
            'Harrison Ford Rutger Hauer', 'Judy Garland'
        ],
        'director': [
            'Frank Darabont', 'Francis Ford Coppola', 'Christopher Nolan',
            'Quentin Tarantino', 'Christopher Nolan', 'Lana Wachowski',
            'Robert Zemeckis', 'David Fincher', 'Jonathan Demme',
            'Ridley Scott', 'James Cameron', 'Roger Allers',
            'Joss Whedon', 'Steven Spielberg', 'George Lucas',
            'Robert Zemeckis', 'James Cameron', 'Ridley Scott',
            'Ridley Scott', 'Victor Fleming'
        ]
    }

    return pd.DataFrame(data)


def main():
    """Main function to demonstrate the movie recommendation system."""
    print("🎬 Movie Recommendation System")
    print("=" * 40)

    # Create sample dataset
    print("Creating sample movie database...")
    movies_df = create_sample_dataset()

    # Initialize recommender
    recommender = MovieRecommender(movies_df)

    # Preprocess data
    print("Preprocessing movie data...")
    recommender.preprocess_data()

    # Build TF-IDF matrix
    print("Building recommendation engine...")
    recommender.build_tfidf_matrix()

    # Compute similarity
    print("Computing movie similarities...")
    recommender.compute_similarity()

    print("\n✅ System ready! Try these examples:")
    print("1. 'The Dark Knight' - superhero action film")
    print("2. 'Pulp Fiction' - crime drama")
    print("3. 'The Matrix' - sci-fi action")
    print("4. 'Titanic' - romantic drama")
    print("5. 'Jurassic Park' - adventure sci-fi")

    while True:
        print("\n" + "=" * 40)
        movie_title = input("Enter a movie title (or 'quit' to exit): ").strip()

        if movie_title.lower() == 'quit':
            print("Thanks for using the movie recommender! 🎬")
            break

        recommendations = recommender.get_recommendations(movie_title, top_n=5)

        if isinstance(recommendations, str):
            print(f"❌ {recommendations}")
        else:
            print(f"\n🎥 Movies similar to '{movie_title}':")
            print("-" * 40)
            for i, rec in enumerate(recommendations, 1):
                print(f"{i}. {rec['title']}")
                print(f"   Similarity: {rec['similarity_score']:.2%}")
                print(f"   Genres: {rec['genres']}")
                print()


if __name__ == "__main__":
    main()