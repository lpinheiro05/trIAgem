Rails.application.routes.draw do
  root 'home#index'  # This sets the root URL to go to the home controller's index action
  get 'home/index'
  resources :patients, only: [:index]
  resources :triage, only: [:new, :create, :index] do
    collection do
      post :continue
    end
  end
end