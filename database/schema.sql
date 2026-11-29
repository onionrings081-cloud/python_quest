-- Python Quest — MySQL schema
-- Generated from SQLAlchemy models. Import this in phpMyAdmin if you
-- prefer to create tables manually instead of running `python database/seed.py`
-- (which creates tables automatically AND inserts sample data).

CREATE DATABASE IF NOT EXISTS python_quest CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE python_quest;

SET FOREIGN_KEY_CHECKS=0;

CREATE TABLE achievements (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	code VARCHAR(50) NOT NULL, 
	name VARCHAR(100) NOT NULL, 
	description TEXT, 
	icon VARCHAR(50), 
	coin_reward INTEGER, 
	PRIMARY KEY (id), 
	UNIQUE (code)
);

CREATE TABLE missions (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	title VARCHAR(150) NOT NULL, 
	description TEXT, 
	mission_type VARCHAR(30), 
	target_count INTEGER, 
	action_type VARCHAR(30), 
	xp_reward INTEGER, 
	is_active BOOL, 
	PRIMARY KEY (id)
);

CREATE TABLE users (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	full_name VARCHAR(120) NOT NULL, 
	username VARCHAR(64) NOT NULL, 
	email VARCHAR(120) NOT NULL, 
	password_hash VARCHAR(255) NOT NULL, 
	`role` VARCHAR(20) NOT NULL, 
	is_active_account BOOL, 
	theme_preference VARCHAR(10), 
	sound_enabled BOOL, 
	created_at DATETIME, 
	PRIMARY KEY (id)
);

CREATE TABLE worlds (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	name VARCHAR(100) NOT NULL, 
	slug VARCHAR(100) NOT NULL, 
	description TEXT, 
	topic VARCHAR(50) NOT NULL, 
	order_index INTEGER, 
	icon VARCHAR(50), 
	boss_name VARCHAR(100), 
	boss_description TEXT, 
	boss_xp_reward INTEGER, 
	boss_coin_reward INTEGER, 
	is_published BOOL, 
	PRIMARY KEY (id), 
	UNIQUE (slug)
);

CREATE TABLE announcements (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	title VARCHAR(150) NOT NULL, 
	body TEXT NOT NULL, 
	created_at DATETIME, 
	created_by INTEGER, 
	PRIMARY KEY (id), 
	FOREIGN KEY(created_by) REFERENCES users (id)
);

CREATE TABLE coding_challenges (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	world_id INTEGER NOT NULL, 
	lesson_id INTEGER, 
	title VARCHAR(150) NOT NULL, 
	description TEXT NOT NULL, 
	difficulty VARCHAR(20), 
	starter_code TEXT, 
	xp_reward INTEGER, 
	coin_reward INTEGER, 
	time_limit_seconds INTEGER, 
	is_boss_challenge BOOL, 
	order_index INTEGER, 
	is_published BOOL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(world_id) REFERENCES worlds (id)
);

CREATE TABLE coin_transactions (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	user_id INTEGER NOT NULL, 
	amount INTEGER NOT NULL, 
	reason VARCHAR(150), 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);

CREATE TABLE lessons (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	world_id INTEGER NOT NULL, 
	title VARCHAR(150) NOT NULL, 
	explanation TEXT NOT NULL, 
	code_example TEXT, 
	expected_output TEXT, 
	mini_challenge TEXT, 
	order_index INTEGER, 
	xp_reward INTEGER, 
	is_published BOOL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(world_id) REFERENCES worlds (id)
);

CREATE TABLE notifications (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	user_id INTEGER NOT NULL, 
	title VARCHAR(150) NOT NULL, 
	message TEXT, 
	category VARCHAR(30), 
	is_read BOOL, 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);

CREATE TABLE quizzes (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	world_id INTEGER NOT NULL, 
	title VARCHAR(150) NOT NULL, 
	difficulty VARCHAR(20), 
	is_published BOOL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(world_id) REFERENCES worlds (id)
);

CREATE TABLE streaks (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	user_id INTEGER NOT NULL, 
	current_streak INTEGER, 
	longest_streak INTEGER, 
	last_activity_date DATE, 
	PRIMARY KEY (id), 
	UNIQUE (user_id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);

CREATE TABLE student_achievements (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	user_id INTEGER NOT NULL, 
	achievement_id INTEGER NOT NULL, 
	earned_at DATETIME, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_user_achievement UNIQUE (user_id, achievement_id), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	FOREIGN KEY(achievement_id) REFERENCES achievements (id)
);

CREATE TABLE student_missions (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	user_id INTEGER NOT NULL, 
	mission_id INTEGER NOT NULL, 
	progress_count INTEGER, 
	is_completed BOOL, 
	mission_date DATE, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_user_mission_date UNIQUE (user_id, mission_id, mission_date), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	FOREIGN KEY(mission_id) REFERENCES missions (id)
);

CREATE TABLE student_profiles (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	user_id INTEGER NOT NULL, 
	level INTEGER, 
	xp INTEGER, 
	total_xp INTEGER, 
	coins INTEGER, 
	hp INTEGER, 
	max_hp INTEGER, 
	hint_tokens INTEGER, 
	avatar VARCHAR(50), 
	current_world_id INTEGER, 
	challenges_solved INTEGER, 
	challenges_failed INTEGER, 
	quizzes_completed INTEGER, 
	bosses_defeated INTEGER, 
	updated_at DATETIME, 
	PRIMARY KEY (id), 
	UNIQUE (user_id), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	FOREIGN KEY(current_world_id) REFERENCES worlds (id)
);

CREATE TABLE topic_performance (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	user_id INTEGER NOT NULL, 
	topic VARCHAR(50) NOT NULL, 
	correct_points FLOAT, 
	total_points FLOAT, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_user_topic UNIQUE (user_id, topic), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);

CREATE TABLE xp_transactions (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	user_id INTEGER NOT NULL, 
	amount INTEGER NOT NULL, 
	reason VARCHAR(150), 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);

CREATE TABLE coding_submissions (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	user_id INTEGER NOT NULL, 
	challenge_id INTEGER NOT NULL, 
	code TEXT NOT NULL, 
	passed_count INTEGER, 
	total_count INTEGER, 
	is_success BOOL, 
	xp_earned INTEGER, 
	error_message TEXT, 
	submitted_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	FOREIGN KEY(challenge_id) REFERENCES coding_challenges (id)
);

CREATE TABLE hints (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	challenge_id INTEGER NOT NULL, 
	content TEXT NOT NULL, 
	coin_cost INTEGER, 
	order_index INTEGER, 
	PRIMARY KEY (id), 
	FOREIGN KEY(challenge_id) REFERENCES coding_challenges (id)
);

CREATE TABLE lesson_completions (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	user_id INTEGER NOT NULL, 
	lesson_id INTEGER NOT NULL, 
	completed_at DATETIME, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_user_lesson UNIQUE (user_id, lesson_id), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	FOREIGN KEY(lesson_id) REFERENCES lessons (id)
);

CREATE TABLE quiz_attempts (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	user_id INTEGER NOT NULL, 
	quiz_id INTEGER NOT NULL, 
	score_percent FLOAT, 
	correct_count INTEGER, 
	total_count INTEGER, 
	xp_earned INTEGER, 
	completed_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	FOREIGN KEY(quiz_id) REFERENCES quizzes (id)
);

CREATE TABLE quiz_questions (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	quiz_id INTEGER NOT NULL, 
	question_type VARCHAR(30), 
	prompt TEXT NOT NULL, 
	code_snippet TEXT, 
	options_json TEXT, 
	correct_answer VARCHAR(255) NOT NULL, 
	explanation TEXT, 
	xp_reward INTEGER, 
	coin_reward INTEGER, 
	order_index INTEGER, 
	PRIMARY KEY (id), 
	FOREIGN KEY(quiz_id) REFERENCES quizzes (id)
);

CREATE TABLE test_cases (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	challenge_id INTEGER NOT NULL, 
	stdin_input TEXT, 
	expected_output TEXT NOT NULL, 
	is_hidden BOOL, 
	order_index INTEGER, 
	PRIMARY KEY (id), 
	FOREIGN KEY(challenge_id) REFERENCES coding_challenges (id)
);

CREATE TABLE student_hint_usage (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	user_id INTEGER NOT NULL, 
	hint_id INTEGER NOT NULL, 
	used_at DATETIME, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_user_hint UNIQUE (user_id, hint_id), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	FOREIGN KEY(hint_id) REFERENCES hints (id)
);

CREATE TABLE daily_quiz_answers (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	user_id INTEGER NOT NULL, 
	quiz_date DATE NOT NULL, 
	slot INTEGER NOT NULL, 
	question_key VARCHAR(20) NOT NULL, 
	options_json TEXT NOT NULL, 
	chosen_index INTEGER, 
	is_correct BOOL, 
	xp_earned INTEGER, 
	coins_earned INTEGER, 
	answered_at DATETIME, 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_dq_user_date_slot UNIQUE (user_id, quiz_date, slot), 
	CONSTRAINT uq_dq_user_date_question UNIQUE (user_id, quiz_date, question_key), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);

CREATE INDEX ix_dq_user_date ON daily_quiz_answers (user_id, quiz_date);

SET FOREIGN_KEY_CHECKS=1;